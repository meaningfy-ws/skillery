#!/usr/bin/env python3
"""Read a repository's skillery settings. Standard library only (Python 3.11).

    python3 scripts/quality/skillery_conf.py show <root>

The settings are the keys of skillery-conf.toml at the repository root; an absent key, and an absent
file, mean the default. While that file is absent, development-style.toml and quality-profile.toml
are read instead (until 6.0.0). `show` prints six `key=value` lines: found, style, tier and
archetype as written (empty when absent), decided and overrides.
Exit codes: 0 read, 2 cannot read, with one line that names the file.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import NamedTuple

try:
    import tomllib
except ImportError:
    print("needs Python 3.11", file=sys.stderr)
    sys.exit(2)

CONF = "skillery-conf.toml"
OLD_STYLE = "development-style.toml"
OLD_PROFILE = "quality-profile.toml"
STYLES = "scripts/quality/development-styles.tsv"
DEFAULT_STYLE = "engineered"
# A setting of a scaffolded repository is one key of skillery-conf.toml, read through this file, and
# absent means its default. A new setting is one more row here, never a file of its own.
KEYS = {
    "style": DEFAULT_STYLE,
    "tier": "the default tier of the style, in the style table",
    "archetype": "product",
    "gate": "no entry",
    "override": "no override",
}
OVERRIDE_HEADER = re.compile(r"\s*\[\[\s*override\s*\]\]")
NAME = re.compile(r"[\w-]+")
STYLE_FIELDS = 3


class UnreadableError(Exception):
    """The settings cannot be read; the message names the file."""


class Settings(NamedTuple):
    """The answer: `style`, `tier` and `archetype` as written, None when absent."""

    style: str | None
    tier: str | None
    archetype: str | None
    gate: list
    override: list
    files: tuple  # the names read; empty when all is default
    style_file: str  # the file a finding on the style or a gate entry names
    profile_file: str  # the same for the tier, the archetype and the overrides
    override_lines: list  # the line of each [[override]] header in profile_file


def read_optional(path):
    """The file's text, or None when there is no such file; a broken link is no absent file."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, ValueError) as error:
        if isinstance(error, FileNotFoundError) and not path.is_symlink():
            return None
        raise UnreadableError(f"{path}: cannot read: {error}") from error


def table_of(text, name):
    """The TOML table of a text, empty for an absent file."""
    try:
        return tomllib.loads(text or "")
    except tomllib.TOMLDecodeError as error:
        raise UnreadableError(f"{name}: cannot read: {error}") from error


def tables(table, key, name):
    """The [[key]] tables."""
    found = table.get(key, [])
    if not isinstance(found, list) or not all(isinstance(item, dict) for item in found):
        raise UnreadableError(f"{name}: {key}: not a list of tables")
    return found


def parse(new, old_style, old_profile):
    """The Settings of three texts, None for an absent file."""
    texts = {CONF: new, OLD_STYLE: old_style, OLD_PROFILE: old_profile}
    files = tuple(name for name, text in texts.items() if text is not None)
    if new is not None and len(files) > 1:
        raise UnreadableError(f"{files[1]} and {CONF} both exist: run skillery_conf.py move")
    style_file = OLD_STYLE if old_style is not None else CONF
    profile_file = OLD_PROFILE if old_profile is not None else CONF
    style_table = table_of(texts[style_file], style_file)
    profile_table = table_of(texts[profile_file], profile_file)
    for key in table_of(new, CONF):
        if key not in KEYS:
            raise UnreadableError(f"{CONF}: {key}: unknown key")
    lines = (texts[profile_file] or "").split("\n")
    return Settings(
        style=style_table.get("style"),
        tier=profile_table.get("tier"),
        archetype=profile_table.get("archetype"),
        gate=tables(style_table, "gate", style_file),
        override=tables(profile_table, "override", profile_file),
        files=files,
        style_file=style_file,
        profile_file=profile_file,
        override_lines=[n for n, line in enumerate(lines, start=1) if OVERRIDE_HEADER.match(line)],
    )


def read(root):
    """The Settings of the repository at `root`."""
    return parse(*(read_optional(Path(root) / name) for name in (CONF, OLD_STYLE, OLD_PROFILE)))


def tier_of(answer, table_text):
    """The tier written, else the default tier of the style; `table_text` is the style table's."""
    if answer.tier is not None:
        return answer.tier
    if table_text is None:
        raise UnreadableError(
            f"{STYLES}: missing, and no tier is written: re-run the scaffold with --skip-existing"
        )
    style = DEFAULT_STYLE if answer.style is None else answer.style
    for line in table_text.splitlines():
        fields = line.split("\t")
        if fields[0] == style and len(fields) == STYLE_FIELDS:
            return fields[2]
    raise UnreadableError(f"{answer.style_file}: style: unknown style {style!r}")


def shown(value, key, name):
    """A written name as `show` prints it. An empty one would read as an absent key: refused."""
    if value is None:
        return ""
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise UnreadableError(f"{name}: {key}: not a name: {value!r}")
    return value


def show(root):
    """The six lines the scaffold reads."""
    answer = read(root)
    decision = answer.gate[-1].get("decision") if answer.gate else None
    decided = isinstance(decision, str) and bool(decision.strip())
    return [
        f"found={int(bool(answer.files))}",
        f"style={shown(answer.style, 'style', answer.style_file)}",
        f"tier={shown(answer.tier, 'tier', answer.profile_file)}",
        f"archetype={shown(answer.archetype, 'archetype', answer.profile_file)}",
        f"decided={int(decided)}",
        f"overrides={len(answer.override)}",
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read a repository's skillery settings.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show", help="print the settings as key=value lines").add_argument("root")
    args = parser.parse_args(argv)
    try:
        print("\n".join(show(args.root)))
    except UnreadableError as error:
        print(" ".join(str(error).split()), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
