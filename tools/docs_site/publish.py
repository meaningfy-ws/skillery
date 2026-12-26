"""Publish one release's docs to the gh-pages branch (standard library only).

    publish.py source-ref 5.2.0             # the commit the docs of that release are built from
    publish.py deploy 5.2.0 <built> --push  # add the built site as version 5.2.0

`gh-pages` holds one folder per version, a copy of one of them as `latest/` and `versions.json`.
`latest` moves only when the version is the newest release tag, so rebuilding an old release
leaves it in place.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_VERSION = re.compile(r"\d+\.\d+\.\d+", re.ASCII)
_BRANCH = "gh-pages"
_LATEST = "latest"
_SOURCE_REF = "source-ref"


def _key(version: str) -> tuple[int, ...]:
    if not _VERSION.fullmatch(version):
        raise ValueError(f"not a release version (X.Y.Z): {version!r}")
    return tuple(int(part) for part in version.split("."))


def is_newest(version: str, tags: list[str]) -> bool:
    mine = _key(version)
    released = [tag[1:] for tag in tags if tag.startswith("v") and _VERSION.fullmatch(tag[1:])]
    return all(mine >= _key(other) for other in released)


def source_ref(tag: str, subject: str) -> str:
    """A release commit on `releases` names the main commit it was made from; else the tag itself."""
    named = re.search(r"\(main ([0-9a-f]{7,40})\)$", subject)
    return named[1] if named else tag


def _replace(folder: Path, site: Path) -> None:
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(site, folder)


def place(version: str, site: Path, pages: Path, newest: bool) -> None:
    """Copy the built `site` into the `pages` folder as `version` and record it."""
    index = pages / "versions.json"
    versions = {entry["version"]: entry for entry in json.loads(index.read_text())}
    entry = versions.setdefault(version, {"version": version, "title": version, "aliases": []})
    _replace(pages / version, site)
    if newest:
        for other in versions.values():
            other["aliases"] = [alias for alias in other["aliases"] if alias != _LATEST]
        entry["aliases"].append(_LATEST)
        _replace(pages / _LATEST, site)
    ordered = sorted(versions.values(), key=lambda item: _key(item["version"]), reverse=True)
    index.write_text(json.dumps(ordered, indent=2) + "\n")


def _git(*args: str, cwd: Path | None = None) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


def _has(ref: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", ref], capture_output=True).returncode == 0


def deploy(version: str, site: Path, push: bool) -> None:
    """Commit the version on the local `gh-pages` branch, through a temporary worktree."""
    newest = is_newest(version, _git("tag", "--list", "v*").split())
    start = [_BRANCH] if _has(f"refs/heads/{_BRANCH}") else ["-b", _BRANCH, f"origin/{_BRANCH}"]
    with tempfile.TemporaryDirectory() as tmp:
        pages = Path(tmp) / _BRANCH
        _git("worktree", "add", str(pages), *start)
        try:
            place(version, site, pages, newest)
            _git("add", "-A", "-f", cwd=pages)
            if _git("status", "--porcelain", cwd=pages):
                _git("commit", "-m", f"docs: publish {version}", cwd=pages)
            if push:
                _git("push", "origin", _BRANCH, cwd=pages)
        finally:
            _git("worktree", "remove", "--force", str(pages))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("source-ref").add_argument("version")
    deploying = actions.add_parser("deploy")
    deploying.add_argument("version")
    deploying.add_argument("site", type=Path, help="the folder Antora built")
    deploying.add_argument("--push", action="store_true", help="push gh-pages to origin")
    args = parser.parse_args()
    _key(args.version)
    if args.action == _SOURCE_REF:
        tag = f"v{args.version}"
        ref = source_ref(tag, _git("log", "-1", "--format=%s", f"refs/tags/{tag}").strip())
        if not _has(f"{ref}:docs/antora.yml"):
            sys.exit(f"{tag} holds no docs/antora.yml: its published docs stay as they are")
        print(ref)
        return
    if not (args.site / "index.html").is_file():
        sys.exit(f"no built site in {args.site}")
    deploy(args.version, args.site.resolve(), args.push)


if __name__ == "__main__":
    main()
