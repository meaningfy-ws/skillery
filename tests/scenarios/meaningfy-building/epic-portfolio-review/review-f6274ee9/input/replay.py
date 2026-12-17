#!/usr/bin/env python3
"""Rebuild the fixture repository from history.json, next to this script.

`python3 replay.py` writes `repo/` (a repository at the last commit of the history) and
`repo.head` (its HEAD hash). Dates are fixed, so the hashes repeat on every run. It refuses
to run when `repo` already exists.
"""
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

GIT_CONFIG = ["-c", "user.name=fixture", "-c", "user.email=fixture@invalid",
              "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]


@dataclass(frozen=True)
class Commit:
    """One commit of the history: when, what it says and the files it writes."""
    date: str
    message: str
    files: tuple  # of (path, text)


def load_history(text):
    """The commits of a history.json text, in file order."""
    return [Commit(c["date"], c["message"], tuple(c["files"].items())) for c in json.loads(text)["commits"]]


def run_git(repo, *args, date=None):
    """Run git in `repo` without a shell; return its stdout. `date` fixes author and committer dates."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_", "GIT_CONFIG_"))}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    done = subprocess.run(["git", *GIT_CONFIG, *args], cwd=repo, env=env, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def write_files(repo, commit):
    """Write the files of one commit under `repo`."""
    for path, text in commit.files:
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def replay(commits, repo):
    """Create `repo` and commit every entry in order; return the HEAD hash."""
    repo.mkdir()
    run_git(repo, "init", "-q", "-b", "main")
    for commit in commits:
        write_files(repo, commit)
        run_git(repo, "add", "-A")
        run_git(repo, "commit", "--allow-empty", "-q", "-m", commit.message, date=commit.date)
    return run_git(repo, "rev-parse", "HEAD")


def escaping(commits, repo):
    """The first history path that would land outside `repo`, or None."""
    root = repo.resolve()
    return next((p for c in commits for p, _ in c.files if not (root / p).resolve().is_relative_to(root)), None)


def main():
    """Entry point: build `repo/` and `repo.head` beside this script; 1 when `repo` exists or a path escapes it."""
    here = Path(__file__).resolve().parent
    repo = here / "repo"
    if repo.exists() or repo.is_symlink():
        print(f"replay: {repo} exists; remove it first", file=sys.stderr)
        return 1
    commits = load_history((here / "history.json").read_text(encoding="utf-8"))
    bad = escaping(commits, repo)
    if bad:
        print(f"replay: history path {bad} escapes {repo}", file=sys.stderr)
        return 1
    head = replay(commits, repo)
    (here / "repo.head").write_text(head + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
