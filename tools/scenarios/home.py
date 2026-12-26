"""Scratch home of a scenario session (scenario-runner D-3, DEC-19, RISK-4).

The login is a secret: it is copied only into `<home>/.claude/.credentials.json` (mode 0600), never
read into a message, never logged, denied to the session's file tools, and removed in `finally`.
External commands go through an injected `run(args, cwd, env)` taking an argument list, never a shell.
"""

import json
import re
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager, suppress
from pathlib import Path

from tools.trigger_run import scratch_env

PREFIX = "skillery-scenario-"
MARKETPLACE = "meaningfy-skillery"
CREDENTIALS = ".credentials.json"
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")

Run = Callable[[list[str], Path, dict[str, str]], None]


class HomeError(Exception):
    """A scratch home could not be made safely. Messages never carry login content."""


class LoginMissingError(HomeError):
    pass


class LoginExpiredError(HomeError):
    pass


LoginMissing = LoginMissingError
LoginExpired = LoginExpiredError


def run_command(args: list[str], cwd: Path, env: dict[str, str]) -> None:
    """The real runner: an argument list, no shell, output captured and not echoed."""
    try:
        subprocess.run(args, cwd=cwd, env=env, check=True, capture_output=True, timeout=600)
    except (subprocess.SubprocessError, OSError) as exc:
        raise HomeError(
            f"command failed: {args[0]} {' '.join(args[1:3])} ({type(exc).__name__})"
        ) from None


def _inside(path: Path, repo: Path) -> bool:
    p, r = path.resolve(), repo.resolve()
    return p == r or r in p.parents


def sweep(tmp_root: Path | None = None) -> list[Path]:
    """Remove every leftover scratch home (a killed run); symlinks are unlinked, never followed.

    The login goes first; a home that could not be removed is left out of the result."""
    root = Path(tmp_root or tempfile.gettempdir())
    removed = []
    for p in sorted(root.glob(f"{PREFIX}*")):
        if p.is_symlink():
            p.unlink()
        elif p.is_dir():
            with suppress(OSError):
                _remove_login(p)
            shutil.rmtree(p, ignore_errors=True)
            if p.exists():
                continue  # stuck: not reported as removed (D-21)
        else:
            continue
        removed.append(p)
    return removed


def make_home(repo: Path, tmp_root: Path | None = None) -> Path:
    root = Path(tmp_root or tempfile.gettempdir())
    if _inside(root, repo):
        raise HomeError("the temporary folder resolves inside the repository")
    home = Path(tempfile.mkdtemp(prefix=PREFIX, dir=root.resolve())).resolve()
    try:
        (home / ".claude").mkdir(mode=0o700)
    except OSError:
        shutil.rmtree(home, ignore_errors=True)
        raise
    return home


def check_login(login: Path, repo: Path, now: float | None = None) -> None:
    """Refuse a missing, unreadable or expired login."""
    login = Path(login)
    if _inside(login, repo):
        raise HomeError("the login path resolves inside the repository")
    if not login.is_file():
        raise LoginMissing("no login found: log in with `claude` first")
    try:
        expires = json.loads(login.read_text()).get("claudeAiOauth", {}).get("expiresAt")
    except (ValueError, AttributeError, OSError):
        raise HomeError("the login file is unreadable") from None
    if isinstance(expires, bool) or not isinstance(expires, (int, float)):
        raise LoginExpired("the login has no valid expiry: log in with `claude` again") from None
    if expires / 1000 <= (time.time() if now is None else now):
        raise LoginExpired("the login has expired: log in with `claude` again")


def copy_login(login: Path, home: Path, repo: Path, now: float | None = None) -> Path:
    """Copy the owner's login into the home, once `check_login` accepts it."""
    check_login(login, repo, now)
    dest = home / ".claude" / CREDENTIALS
    dest.touch(mode=0o600)
    shutil.copyfile(login, dest)
    dest.chmod(0o600)
    return dest


def write_settings(home: Path) -> Path:
    """Deny the session's file tools the home's `.claude/` (the login sits there, DEC-19)."""
    guard = (
        f"/{home}/.claude/"  # `//path` is absolute in a permission rule; one `/` is relative (D-19)
    )
    deny = [f"{tool}({guard}**)" for tool in ("Read", "Edit", "Write", "Grep", "Glob")]
    path = home / ".claude" / "settings.json"
    path.write_text(json.dumps({"permissions": {"deny": deny}}, indent=2))
    return path


def install_bundles(home: Path, repo: Path, bundles: Sequence[str], run: Run) -> None:
    """Install the bundles from the working tree into the scratch config."""
    for b in bundles:
        if not _NAME.fullmatch(b):
            raise HomeError(f"not a bundle name: {b!r}")
    env = scratch_env(str(home))
    run(["claude", "plugin", "marketplace", "add", str(Path(repo).resolve())], home, env)
    for b in bundles:
        run(["claude", "plugin", "install", f"{b}@{MARKETPLACE}"], home, env)


def commit_input(home: Path, input_dir: Path, run: Run) -> Path:
    """Copy `input/` into `work/` (symlinks kept, not followed) and commit it."""
    work = home / "work"
    shutil.copytree(input_dir, work, symlinks=True)
    env = scratch_env(str(home))
    ident = ["-c", "user.name=scenario", "-c", "user.email=scenario@localhost"]
    run(["git", "init", "-q"], work, env)
    run(["git", "add", "-A"], work, env)
    run(["git", *ident, "commit", "-q", "--allow-empty", "-m", "input"], work, env)
    return work


def _remove_login(home: Path) -> None:
    """Restore write permission on `.claude` (a session may have locked it), then unlink the login."""
    claude = home / ".claude"
    try:
        if claude.is_dir() and not claude.is_symlink():
            claude.chmod(0o700)
    finally:
        (claude / CREDENTIALS).unlink(missing_ok=True)


def _git_log(work: Path, env: dict[str, str]) -> str:
    """`git log --stat` of the working copy as text; empty when git cannot say."""
    try:
        done = subprocess.run(
            ["git", "--no-pager", "log", "--stat"],
            cwd=work,
            env=env,
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (subprocess.SubprocessError, OSError):
        return ""
    return done.stdout


def _holds_token(folder: Path, needles: Sequence[bytes]) -> bool:
    """True when a name, a symlink target or a file's bytes under `folder` holds any of the tokens."""
    pending = [folder]
    while pending:
        try:
            entries = list(pending.pop().iterdir())
        except OSError:
            continue
        for path in entries:
            texts = [path.name.encode(errors="surrogateescape")]
            if path.is_symlink():
                texts.append(str(path.readlink()).encode(errors="surrogateescape"))
            elif path.is_file():
                texts.append(path.read_bytes())
            elif path.is_dir():
                pending.append(path)
            if any(n in t for n in needles for t in texts):
                return True
    return False


def _unlock(path: Path) -> None:
    """Make every directory under `path` (and `path`) owner-writable, so a copy never keeps a read-only
    mode from its source and can always be deleted. Symlinks are not followed."""
    try:
        if path.is_symlink() or not path.is_dir():
            return
        path.chmod(0o700)
        for child in path.iterdir():
            _unlock(child)
    except OSError:
        pass


def _destroy(dest: Path) -> None:
    """Delete the kept copy for certain: a copy that still exists is an error, never a silent pass."""
    _unlock(dest)
    shutil.rmtree(dest, ignore_errors=True)
    if dest.exists():
        raise HomeError("the kept copy could not be deleted")


def keep(home: Path, dest: Path, tokens: str | Sequence[str]) -> Path | None:
    """Keep a run's evidence at `dest` (D-33, INV-6): `work/` without `.git`, `git log --stat` as
    `git-log.txt`, the transcript folder as `transcript/`. Only after the login is removed.

    `tokens` is one token or every secret of the login (access and refresh); a hit on any of them
    deletes the copy. Returns `dest`, or None when the scan found one."""
    given: Sequence[object] = [tokens] if isinstance(tokens, str) else list(tokens)
    if not given or not all(isinstance(t, str) and t for t in given):
        raise HomeError("no token to scan for: nothing is kept")
    needles = [t.encode() for t in given if isinstance(t, str)]
    if (home / ".claude" / CREDENTIALS).exists():
        raise HomeError("the login is still in the home: nothing is kept")
    dest = Path(dest)
    if dest.exists():
        raise HomeError("the keep folder already exists")
    try:
        work = home / "work"
        if work.is_dir():
            shutil.copytree(
                work, dest / "work", symlinks=True, ignore=shutil.ignore_patterns(".git")
            )
            (dest / "git-log.txt").write_text(_git_log(work, scratch_env(str(home))))
        else:
            dest.mkdir(parents=True)
        transcripts = home / ".claude" / "projects"
        if transcripts.is_dir():
            shutil.copytree(transcripts, dest / "transcript", symlinks=True)
        _unlock(dest)
        if _holds_token(dest, needles):
            _destroy(dest)
            return None
    except Exception as exc:  # an unscanned copy never stays, whatever failed
        _destroy(dest)
        raise HomeError(f"the keep step failed ({type(exc).__name__})") from None
    return dest


def remove_home(home: Path) -> None:
    """Login first, then the whole home; each step runs even if the other fails."""
    try:
        _remove_login(home)
    finally:
        shutil.rmtree(home, ignore_errors=True)


@contextmanager
def scratch_home(
    repo: Path,
    login: Path,
    input_dir: Path,
    bundles: Sequence[str],
    run: Run = run_command,
    tmp_root: Path | None = None,
) -> Iterator[Path]:
    sweep(tmp_root)
    home = make_home(repo, tmp_root)
    try:
        copy_login(login, home, repo)
        write_settings(home)
        install_bundles(home, repo, bundles, run)
        commit_input(home, input_dir, run)
        yield home
    finally:
        remove_home(home)
