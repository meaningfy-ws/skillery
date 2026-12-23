"""Publish one release's docs to the gh-pages branch with mike (standard library only).

    publish.py source-ref 5.0.0      # the commit the docs of that release are built from
    publish.py deploy 5.0.0 --push   # run in a tree of that commit

`latest` moves only when the version is the newest release tag, so rebuilding an old release
leaves it in place.
"""

import argparse
import re
import subprocess

_VERSION = re.compile(r"\d+\.\d+\.\d+")


def _key(version):
    if not _VERSION.fullmatch(version):
        raise ValueError(f"not a release version (X.Y.Z): {version!r}")
    return tuple(int(part) for part in version.split("."))


def is_newest(version, tags):
    released = [tag[1:] for tag in tags if tag.startswith("v") and _VERSION.fullmatch(tag[1:])]
    return all(_key(version) >= _key(other) for other in released)


def source_ref(tag, subject):
    """A release commit on `releases` names the main commit it was made from; else the tag itself."""
    named = re.search(r"\(main ([0-9a-f]{7,40})\)$", subject)
    return named[1] if named else tag


def mike_commands(version, newest, push):
    _key(version)
    flags = ["--push"] if push else []
    deploy = ["mike", "deploy", *flags, "--alias-type=copy"]
    if not newest:
        return [[*deploy, version]]
    return [[*deploy, "--update-aliases", version, "latest"],
            ["mike", "set-default", *flags, "latest"]]


def _git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["source-ref", "deploy"])
    parser.add_argument("version")
    parser.add_argument("--push", action="store_true", help="push gh-pages to origin")
    args = parser.parse_args()
    _key(args.version)
    if args.action == "source-ref":
        tag = f"v{args.version}"
        print(source_ref(tag, _git("log", "-1", "--format=%s", f"refs/tags/{tag}").strip()))
        return
    newest = is_newest(args.version, _git("tag", "--list", "v*").split())
    for command in mike_commands(args.version, newest, args.push):
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
