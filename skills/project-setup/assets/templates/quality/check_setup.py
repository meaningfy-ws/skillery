#!/usr/bin/env python3
"""Report how far a scaffolded repository has drifted from the current scaffold. Standard library only.

    python3 scripts/quality/check_setup.py MANIFEST [root]

MANIFEST is skillery's quality/setup-manifest.json (`make check-setup` downloads it). Under `root`
(default: the current folder) it reports, as `file:line: topic: reason`, sorted: files the scaffold
lays down and the repository lacks, pins (QUALITY_VERSION, the AGENTS.md template version) behind the
manifest, and scripts under scripts/quality/ whose bytes differ from the manifest's. A pin ahead is
not a finding. Where check_profile.py and the profile exist, its lines are repeated once. Silent when
current. Exit codes: 0 current, 1 a finding, 2 cannot read (the larger of its own and the profile check's).
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

MANIFEST_KEYS = ("version", "quality_version", "template_version", "openspec_version", "files", "scripts")


class Unreadable(Exception):
    """An input cannot be read; the message is one line naming the file."""


def read_manifest(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Unreadable(f"{path}:1: manifest: cannot read ({error})") from error
    if not isinstance(data, dict) or any(key not in data for key in MANIFEST_KEYS):
        raise Unreadable(f"{path}:1: manifest: lacks one of {', '.join(MANIFEST_KEYS)}")
    if not isinstance(data["files"], dict) or not isinstance(data["scripts"], dict):
        raise Unreadable(f"{path}:1: manifest: files and scripts must be objects")
    return data


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None


def parse_version(text):
    """Integer tuple of `v1.2.3` or `1.2.3`; None when it does not parse."""
    parts = text.removeprefix("v").split(".")
    return tuple(int(p) for p in parts) if parts and all(p.isdigit() for p in parts) else None


def pin_line(lines, pattern):
    """(line number, value) of the first match, else (1, None)."""
    for number, line in enumerate(lines, start=1):
        if found := re.match(pattern, line):
            return number, found.group(1)
    return 1, None


def behind(label, path, line, have, want):
    """One finding line when `have` is behind `want`, unparseable or missing; none when ahead or equal."""
    if have is None:
        return [f"{path}:{line}: versions: {label} missing"]
    have_v, want_v = parse_version(have), parse_version(want)
    if have_v is None or want_v is None:
        return [f"{path}:{line}: versions: {label} {have} is not a version"]
    return [f"{path}:{line}: versions: {label} {have} is behind {want}"] if have_v < want_v else []


def expected_files(manifest, profile_key):
    files = manifest["files"]
    if profile_key is not None:
        if profile_key not in files:
            raise Unreadable(f"quality-profile.toml:1: manifest: has no key {profile_key}")
        return set(files[profile_key])
    return set.intersection(*(set(paths) for paths in files.values())) if files else set()


def profile_key(root):
    text = read_text(root / "quality-profile.toml")
    if text is None:
        return None
    archetype = re.search(r'^archetype\s*=\s*"([^"]*)"', text, re.MULTILINE)
    tier = re.search(r'^tier\s*=\s*"([^"]*)"', text, re.MULTILINE)
    return f"{archetype.group(1)}/{tier.group(1)}" if archetype and tier else None


def problems(manifest, root):
    root = Path(root)
    found = []
    key = profile_key(root)
    if key is None:
        found.append("quality-profile.toml:1: files: missing")
    for path in sorted(expected_files(manifest, key)):
        if not (root / path).exists() and not (root / path).is_symlink():
            found.append(f"{path}:1: files: missing")
    makefile = read_text(root / "Makefile")
    if makefile is not None:
        line, have = pin_line(makefile.splitlines(), r"QUALITY_VERSION\s*[:?]?=\s*(\S*)")
        found += behind("QUALITY_VERSION", "Makefile", line, have or None, manifest["quality_version"])
    agents = read_text(root / "AGENTS.md")
    if agents is not None:
        line, have = pin_line(agents.splitlines(), r".*?<!--\s*meaningfy-template-version:\s*(\S+?)\s*-->")
        found += behind("template", "AGENTS.md", line, have, manifest["template_version"])
    for path, digest in sorted(manifest["scripts"].items()):
        target = root / path
        if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            found.append(f"{path}:1: versions: differs from {manifest['version']}")
    return sorted(found)


def profile_lines(root):
    """(lines, exit code) of check_profile.py when it and the profile exist; else ([], 0)."""
    script = root / "scripts/quality/check_profile.py"
    if not script.is_file() or not (root / "quality-profile.toml").is_file():
        return [], 0
    done = subprocess.run([sys.executable, str(script), str(root)], capture_output=True, text=True)
    if done.stderr:
        print(done.stderr, end="", file=sys.stderr)
    return done.stdout.splitlines(), done.returncode


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if not args:
        print("usage: check_setup.py MANIFEST [root]", file=sys.stderr)
        return 2
    root = Path(args[1] if len(args) > 1 else ".")
    try:
        found = problems(read_manifest(args[0]), root)
    except Unreadable as error:
        print(error, file=sys.stderr)
        return 2
    lines, profile_exit = profile_lines(root)
    found = sorted(found + lines)
    if found:
        print("\n".join(found))
    return max(1 if found else 0, profile_exit)


if __name__ == "__main__":
    sys.exit(main())
