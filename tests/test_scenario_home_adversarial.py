"""Adversarial tests of the scenario scratch home (task 1.6, scenario-runner D-3, DEC-19, RISK-4).

Attacks the login's secrecy, the removal in `finally`, the repository-containment checks, the sweep's
reach and the command runner. Every command is stubbed; every login is a fake file."""

import ast
import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import pytest

from tools.scenarios import home as scenario_home

REPO = Path(__file__).resolve().parents[1]
SECRET = "sk-ant-FAKE-SECRET-TOKEN"
ROOT = os.geteuid() == 0


class Stub:
    def __init__(self, exc=None, on=None):
        self.calls, self.exc, self.on = [], exc, on

    def __call__(self, args, cwd, env):
        assert isinstance(args, list)
        self.calls.append((list(args), cwd, dict(env)))
        if self.exc and (self.on is None or self.on in args):
            raise self.exc


def _login(tmp_path, oauth=None, raw=None, name="login.json"):
    p = tmp_path / "owner" / name
    p.parent.mkdir(exist_ok=True)
    if raw is not None:
        p.write_bytes(raw)
    else:
        body = {"accessToken": SECRET, "expiresAt": int((time.time() + 3600) * 1000)}
        body.update(oauth or {})
        p.write_text(json.dumps({"claudeAiOauth": body}))
    return p


def _input(tmp_path):
    d = tmp_path / "input"
    d.mkdir(exist_ok=True)
    (d / "a.txt").write_text("hello")
    return d


def _tmp(tmp_path):
    t = tmp_path / "t"
    t.mkdir(exist_ok=True)
    return t


def _homes(tmp):
    return list(tmp.glob("skillery-scenario-*"))


@dataclass(frozen=True)
class _RunOptions:
    bundles: tuple = ()
    login: object = None
    input_dir: object = None
    repo: object = REPO


def _run(tmp_path, run=None, **options):
    given = _RunOptions(**options)
    return scenario_home.scratch_home(
        given.repo,
        given.login or _login(tmp_path),
        given.input_dir or _input(tmp_path),
        list(given.bundles),
        run=run or Stub(),
        tmp_root=_tmp(tmp_path),
    )


# ---- INV-free D-3 rule: removal in `finally` on every path -------------------------------------


def test_keyboard_interrupt_in_the_body_removes_the_home(tmp_path):
    with pytest.raises(KeyboardInterrupt), _run(tmp_path):
        raise KeyboardInterrupt
    assert not _homes(_tmp(tmp_path))


def test_keyboard_interrupt_during_setup_command_removes_the_home(tmp_path):
    with (
        pytest.raises(KeyboardInterrupt),
        _run(tmp_path, run=Stub(exc=KeyboardInterrupt(), on="install"), bundles=["meaningfy-core"]),
    ):
        pass
    assert not _homes(_tmp(tmp_path))


def test_error_during_the_login_copy_removes_a_partial_credential(tmp_path, monkeypatch):
    def torn(src, dst, *a, **k):
        Path(dst).write_text(SECRET[:10])
        raise OSError("disk full")

    monkeypatch.setattr(scenario_home.shutil, "copyfile", torn)
    with pytest.raises(OSError), _run(tmp_path):
        pass
    assert not _homes(_tmp(tmp_path))


def test_missing_input_dir_after_the_login_copy_removes_everything(tmp_path):
    with pytest.raises(FileNotFoundError), _run(tmp_path, input_dir=tmp_path / "no-such-input"):
        pass
    assert not _homes(_tmp(tmp_path))


@pytest.mark.skipif(ROOT, reason="root ignores permission bits")
def test_a_session_that_locks_the_claude_dir_cannot_keep_the_login(tmp_path):
    """found HOME-LOCK-1: chmod 0500 on `.claude` makes the unlink fail and the home survives."""
    tmp = _tmp(tmp_path)
    holder = {}
    try:
        with _run(tmp_path) as h:
            holder["h"] = h
            (h / ".claude").chmod(0o500)
    except OSError:
        pass
    finally:
        h = holder["h"]
        cred = h / ".claude" / ".credentials.json"
        left = cred.exists()
        if (h / ".claude").exists():
            (h / ".claude").chmod(0o700)
        shutil.rmtree(h, ignore_errors=True)
    assert not left, "the login outlived the run"
    assert not _homes(tmp)


def test_remove_home_twice_and_on_a_missing_home_is_quiet(tmp_path):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    scenario_home.remove_home(h)
    scenario_home.remove_home(h)
    assert not h.exists()


# ---- the secret never in a message, log, stream or the repository -----------------------------


@pytest.mark.parametrize(
    "raw",
    [
        b"[" + SECRET.encode(),
        b"\xff\xfe" + SECRET.encode(),
        b"",
        b"null",
        b"[1,2]",
        b'"' + SECRET.encode() + b'"',
        json.dumps({"claudeAiOauth": SECRET}).encode(),
        json.dumps({"claudeAiOauth": None}).encode(),
        json.dumps({"claudeAiOauth": [SECRET]}).encode(),
        b"{}",
    ],
)
def test_malformed_login_never_raises_a_foreign_error_or_leaks(tmp_path, raw):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    try:
        scenario_home.copy_login(_login(tmp_path, raw=raw), h, REPO)
    except scenario_home.HomeError as e:
        assert SECRET not in str(e)
        assert SECRET not in repr(e)
        assert e.__cause__ is None
        assert e.__suppress_context__
    except Exception as e:  # noqa: BLE001
        pytest.fail(f"foreign {type(e).__name__} escaped for {raw[:12]!r}")


@pytest.mark.parametrize("bad", ["0", "yesterday", "", [], {}])
def test_a_non_numeric_expiry_is_not_taken_as_valid(tmp_path, bad):
    """found LOGIN-EXPIRY-1: a non-numeric `expiresAt` skips the expiry check and the login is copied."""
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    with pytest.raises(scenario_home.HomeError):
        scenario_home.copy_login(_login(tmp_path, {"expiresAt": bad}), h, REPO)


def test_expiry_equal_to_now_is_expired_and_one_ms_later_is_not(tmp_path):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    now = 1_700_000_000.0
    with pytest.raises(scenario_home.LoginExpired):
        scenario_home.copy_login(_login(tmp_path, {"expiresAt": int(now * 1000)}), h, REPO, now=now)
    scenario_home.copy_login(_login(tmp_path, {"expiresAt": int(now * 1000) + 1}), h, REPO, now=now)


def test_a_directory_as_login_is_missing_not_a_crash(tmp_path):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    d = tmp_path / "dir"
    d.mkdir()
    with pytest.raises(scenario_home.LoginMissing):
        scenario_home.copy_login(d, h, REPO)


@pytest.mark.skipif(ROOT, reason="root ignores permission bits")
def test_an_unreadable_login_is_refused_without_leaking(tmp_path):
    p = _login(tmp_path)
    p.chmod(0)
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    with pytest.raises(scenario_home.HomeError) as e:
        scenario_home.copy_login(p, h, REPO)
    assert SECRET not in str(e.value)


def test_a_login_symlinked_into_the_repository_is_refused(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    real = repo / "cred.json"
    real.write_text("{}")
    link = tmp_path / "ln.json"
    link.symlink_to(real)
    h = scenario_home.make_home(repo, _tmp(tmp_path))
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.copy_login(link, h, repo)
    assert not (h / ".claude" / ".credentials.json").exists()


def test_a_login_reached_by_dotdot_into_the_repository_is_refused(tmp_path):
    repo = tmp_path / "repo"
    (repo / "sub").mkdir(parents=True)
    (repo / "cred.json").write_text("{}")
    other = tmp_path / "other"
    other.mkdir()
    sneaky = other / ".." / "repo" / "sub" / ".." / "cred.json"
    h = scenario_home.make_home(repo, _tmp(tmp_path))
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.copy_login(sneaky, h, repo)


def test_credential_file_and_claude_dir_are_private(tmp_path):
    with _run(tmp_path) as h:
        assert (h / ".claude").stat().st_mode & 0o077 == 0
        assert (h / ".claude" / ".credentials.json").stat().st_mode & 0o077 == 0
        assert (h / ".claude" / "settings.json").is_file()


def test_credential_replaces_a_preexisting_wide_file_with_private_mode(tmp_path):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    pre = h / ".claude" / ".credentials.json"
    pre.write_text("old")
    pre.chmod(0o666)
    scenario_home.copy_login(_login(tmp_path), h, REPO)
    assert pre.stat().st_mode & 0o077 == 0


def test_nothing_is_printed_or_logged_on_success_or_failure(tmp_path, capsys, caplog):
    caplog.set_level(0)
    with _run(tmp_path, bundles=["meaningfy-core"]):
        pass
    with (
        pytest.raises(scenario_home.HomeError),
        _run(
            tmp_path,
            run=Stub(exc=scenario_home.HomeError("stub"), on="install"),
            bundles=["meaningfy-core"],
        ),
    ):
        pass
    out = capsys.readouterr()
    assert SECRET not in out.out + out.err + caplog.text


def test_the_secret_lands_nowhere_in_the_repository_or_in_the_settings(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    with _run(tmp_path, repo=repo, bundles=["meaningfy-core"]) as h:
        assert SECRET not in (h / ".claude" / "settings.json").read_text()
        assert not any(repo.rglob("*"))
        assert (h / "work" / "a.txt").exists()
        assert not list((h / "work").rglob(".credentials.json"))


def test_the_environment_of_every_command_is_an_allowlist_without_credentials(
    tmp_path, monkeypatch
):
    for k in (
        "ANTHROPIC_API_KEY",
        "CLAUDE_CODE_OAUTH_TOKEN",
        "AWS_SECRET_ACCESS_KEY",
        "GITHUB_TOKEN",
    ):
        monkeypatch.setenv(k, SECRET)
    rec = Stub()
    with _run(tmp_path, run=rec, bundles=["meaningfy-core"]):
        pass
    assert rec.calls
    for _, _, env in rec.calls:
        assert SECRET not in json.dumps(env)
        assert not any("TOKEN" in k or "KEY" in k or "SECRET" in k for k in env)


def test_settings_deny_every_file_tool_for_exactly_the_home_claude_dir(tmp_path):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    deny = json.loads(scenario_home.write_settings(h).read_text())["permissions"]["deny"]
    # `//` is an absolute path in a Claude Code permission rule; one `/` is relative to the settings file (D-19)
    assert deny == [f"{t}(/{h}/.claude/**)" for t in ("Read", "Edit", "Write", "Grep", "Glob")]
    assert all(".." not in d for d in deny)


# ---- mkdtemp resolving inside the repository ---------------------------------------------------


def test_a_temp_root_equal_to_the_repository_is_refused(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.make_home(repo, repo)
    assert not list(repo.iterdir())


def test_a_temp_root_reached_by_dotdot_is_refused(tmp_path):
    repo = tmp_path / "repo"
    (repo / "x").mkdir(parents=True)
    (tmp_path / "elsewhere").mkdir()
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.make_home(repo, tmp_path / "elsewhere" / ".." / "repo" / "x")


def test_a_relative_temp_root_resolving_inside_the_repository_is_refused(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "sub").mkdir(parents=True)
    monkeypatch.chdir(repo / "sub")
    for rel in (".", "..", "../sub"):
        with pytest.raises(scenario_home.HomeError, match="repository"):
            scenario_home.make_home(repo, Path(rel))
    assert not list(repo.rglob("skillery-scenario-*"))


def test_a_relative_repository_path_is_still_compared_by_resolution(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "t").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.make_home(Path("repo"), repo / "t")


def test_a_symlinked_repository_does_not_hide_a_temp_root_inside_it(tmp_path):
    repo = tmp_path / "repo"
    (repo / "t").mkdir(parents=True)
    alias = tmp_path / "alias"
    alias.symlink_to(repo)
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.make_home(alias, repo / "t")


def test_a_sibling_directory_sharing_the_repository_name_prefix_is_allowed(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    sib = tmp_path / "repo-tmp"
    sib.mkdir()
    h = scenario_home.make_home(repo, sib)
    assert not scenario_home._inside(h, repo)


def test_scratch_home_with_a_refused_root_creates_nothing_and_no_login(tmp_path):
    repo = tmp_path / "repo"
    (repo / "t").mkdir(parents=True)
    with (
        pytest.raises(scenario_home.HomeError),
        scenario_home.scratch_home(
            repo, _login(tmp_path), _input(tmp_path), [], run=Stub(), tmp_root=repo / "t"
        ),
    ):
        pass
    assert not list(repo.rglob("*credentials*"))
    assert not list(repo.rglob("skillery-scenario-*"))


# ---- sweep reach ------------------------------------------------------------------------------


def test_sweep_leaves_a_plain_file_with_the_prefix_and_look_alikes(tmp_path):
    tmp = _tmp(tmp_path)
    f = tmp / "skillery-scenario-file"
    f.write_text("x")
    for name in (
        "skillery-scenario",
        "xskillery-scenario-1",
        "skillery-scenarios",
        "Skillery-Scenario-1",
    ):
        (tmp / name).mkdir()
    removed = scenario_home.sweep(tmp)
    assert f.exists()
    assert removed == []
    assert len(list(tmp.iterdir())) == 5


def test_sweep_unlinks_a_symlink_to_a_file_and_keeps_the_target(tmp_path):
    tmp = _tmp(tmp_path)
    target = tmp_path / "keep.txt"
    target.write_text("x")
    (tmp / "skillery-scenario-ln").symlink_to(target)
    scenario_home.sweep(tmp)
    assert target.exists()
    assert not _homes(tmp)


def test_sweep_does_not_follow_a_symlink_inside_a_leftover_home(tmp_path):
    tmp = _tmp(tmp_path)
    precious = tmp_path / "precious"
    precious.mkdir()
    (precious / "f").write_text("x")
    old = tmp / "skillery-scenario-old"
    old.mkdir()
    (old / "inner").symlink_to(precious, target_is_directory=True)
    scenario_home.sweep(tmp)
    assert (precious / "f").exists()
    assert not old.exists()


def test_sweep_of_a_missing_root_is_empty_and_does_not_touch_anything(tmp_path):
    assert scenario_home.sweep(tmp_path / "absent") == []


def test_sweep_takes_a_glob_metacharacter_root_literally(tmp_path):
    weird = tmp_path / "t[ab]*"
    weird.mkdir()
    (weird / "skillery-scenario-1").mkdir()
    other = tmp_path / "ta"
    other.mkdir()
    (other / "skillery-scenario-2").mkdir()
    scenario_home.sweep(weird)
    assert (other / "skillery-scenario-2").exists()


@pytest.mark.skipif(ROOT, reason="root ignores permission bits")
def test_sweep_does_not_report_a_home_it_could_not_remove(tmp_path):
    """found SWEEP-FALSE-1: ignore_errors hides a failed removal; the home and its login are reported gone."""
    tmp = _tmp(tmp_path)
    old = tmp / "skillery-scenario-stuck"
    (old / ".claude").mkdir(parents=True)
    (old / ".claude" / ".credentials.json").write_text(SECRET)
    (old / ".claude").chmod(0o500)
    try:
        removed = scenario_home.sweep(tmp)
        still = old.exists()
    finally:
        if old.exists():
            (old / ".claude").chmod(0o700)
            shutil.rmtree(old, ignore_errors=True)
    assert not (still and removed), "reported removed while the home and its login remain"


# ---- command runner: argument lists, no shell, quiet errors ------------------------------------


def test_run_command_passes_a_list_without_shell_and_captures_output(monkeypatch, tmp_path):
    seen = {}

    def fake(args, **kw):
        seen.update(args=args, **kw)
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(scenario_home.subprocess, "run", fake)
    scenario_home.run_command(["claude", "x; rm -rf /"], tmp_path, {"A": "b"})
    assert isinstance(seen["args"], list)
    assert not seen.get("shell")
    assert seen["capture_output"] is True
    assert seen["check"] is True
    assert seen["timeout"] > 0


@pytest.mark.parametrize(
    "exc",
    [
        subprocess.CalledProcessError(
            1, ["claude"], output=SECRET.encode(), stderr=SECRET.encode()
        ),
        subprocess.TimeoutExpired(["claude"], 1, output=SECRET.encode()),
        FileNotFoundError(SECRET),
        PermissionError(SECRET),
    ],
)
def test_run_command_turns_failures_into_a_quiet_home_error(monkeypatch, tmp_path, exc):
    def boom(*a, **k):
        raise exc

    monkeypatch.setattr(scenario_home.subprocess, "run", boom)
    with pytest.raises(scenario_home.HomeError) as e:
        scenario_home.run_command(["claude", "plugin", "install", "x"], tmp_path, {})
    assert SECRET not in str(e.value)
    assert SECRET not in repr(e.value)
    assert e.value.__cause__ is None
    assert e.value.__suppress_context__


def test_every_subprocess_call_in_home_py_is_a_list_without_shell():
    tree = ast.parse((REPO / "tools" / "scenarios" / "home.py").read_text())
    calls = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id in ("subprocess", "os")
    ]
    assert calls
    for c in calls:
        assert c.func.attr == "run", c.func.attr
        assert isinstance(c.args[0], (ast.List, ast.Name)), "a command string?"
        assert not any(k.arg == "shell" for k in c.keywords)


def test_home_py_uses_no_path_walk_that_python_3_11_lacks():
    """CI runs Python 3.11 and the package says >=3.10: `Path.walk` is 3.12 and later."""
    tree = ast.parse((REPO / "tools" / "scenarios" / "home.py").read_text())
    assert not [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "walk"]


@pytest.mark.parametrize(
    "name", ["a b", "a;b", "-x", ".hidden", "a/../b", "", "é", "a\x00b", "x\n--scope user"]
)
def test_bundle_names_that_are_not_plain_are_refused_before_any_command(tmp_path, name):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    rec = Stub()
    with pytest.raises(scenario_home.HomeError):
        scenario_home.install_bundles(h, REPO, ["meaningfy-core", name], rec)
    assert rec.calls == []


def test_no_command_runs_through_a_shell_even_with_hostile_paths(tmp_path):
    repo = tmp_path / "repo $(touch pwned); `x`"
    repo.mkdir()
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    rec = Stub()
    scenario_home.install_bundles(h, repo, ["meaningfy-core"], rec)
    assert rec.calls[0][0][-1] == str(repo.resolve())
    assert not (tmp_path / "pwned").exists()


def test_commit_input_commands_are_lists_and_run_in_work_with_the_scratch_env(tmp_path):
    h = scenario_home.make_home(REPO, _tmp(tmp_path))
    rec = Stub()
    scenario_home.commit_input(h, _input(tmp_path), rec)
    for _args, cwd, env in rec.calls:
        assert cwd == h / "work"
        assert env["HOME"] == str(h)
        assert "GIT_DIR" not in env
