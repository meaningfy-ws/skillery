#!/usr/bin/env python3
"""Read a repository's skillery settings. Standard library only (Python 3.11).

    python3 scripts/quality/skillery_conf.py show <root>
    python3 scripts/quality/skillery_conf.py move [root]
    python3 scripts/quality/skillery_conf.py init <root> --style <name> --tier <name> \
--archetype <name> --date <date> [--decision <id>] --styles <style table>

The settings are the keys of skillery-conf.toml at the repository root; an absent key, and an absent
file, mean the default. While that file is absent, development-style.toml and quality-profile.toml
are read instead. `show` prints six `key=value` lines: found, style, tier and
archetype as written (empty when absent), decided and overrides.
`move` writes skillery-conf.toml from the two old files, proves that it reads the same and only then
deletes them, naming each comment it leaves out; run again after an interruption, it finishes.
`init` is the scaffold's: it writes the keys that differ from their default, and a `setup` entry for a
style that is not the default or has a decision; no file when there is neither, and never over a
settings file.
Exit codes: 0 done, 2 cannot read, move or write, with one line that names the file or the option.
"""

import argparse
import os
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
TABLE_HEADER = re.compile(r"^[ \t]*\[", re.MULTILINE)
COMMENT = "#"
HEAD = "# The skillery settings of this repository; an absent key means its default.\n"
# The text that shows a check script can work with the new file.
MOVE_NEEDS = {
    "check_style.py": "skillery_conf",
    "check_profile.py": "skillery_conf",
    "check_setup.py": "skillery_conf",
    "check_test_integrity.py": "settings_of",
}
OLD_KEYS = {OLD_STYLE: ("style", "gate"), OLD_PROFILE: ("tier", "archetype", "override")}
SETUP_ENTRY = {"outcome": "setup", "to": DEFAULT_STYLE}


class UnreadableError(Exception):
    """The settings cannot be read or moved; the message names the file."""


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


def read_optional(path, newline=None):
    """The file's text, or None when there is no such file; a broken link is no absent file.

    `newline=""` keeps the line ends as they are in the file."""
    try:
        with path.open(encoding="utf-8", newline=newline) as file:
            return file.read()
    except (OSError, ValueError) as error:
        if isinstance(error, FileNotFoundError) and not path.is_symlink():
            return None
        raise UnreadableError(f"{path}: cannot read: {error}") from error


def table_of(text, name):
    """The TOML table of a text, empty for an absent file."""
    try:
        return tomllib.loads(text or "")
    except (ValueError, RecursionError) as error:  # malformed, a huge integer, deep nesting
        raise UnreadableError(f"{name}: cannot read: {error}") from error


def tables(table, key, name):
    """The [[key]] tables."""
    found = table.get(key, [])
    if not isinstance(found, list) or not all(isinstance(item, dict) for item in found):
        raise UnreadableError(f"{name}: {key}: not a list of tables")
    return found


def refuse_inner_names(answer):
    """Stop on a name that is found only below a table header: TOML gives it to that table, and the
    setting would read as its default."""
    read_tables = (
        ("gate", answer.gate, answer.style_file),
        ("override", answer.override, answer.profile_file),
    )
    for key in ("style", "tier", "archetype"):
        for inner, items, name in read_tables:
            if getattr(answer, key) is None and any(key in item for item in items):
                raise UnreadableError(
                    f"{name}: {key}: inside a [[{inner}]] table: move it above the first table"
                )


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
    answer = Settings(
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
    refuse_inner_names(answer)
    return answer


def read(root):
    """The Settings of the repository at `root`."""
    return parse(*(read_optional(Path(root) / name) for name in (CONF, OLD_STYLE, OLD_PROFILE)))


def tier_of(answer, table_text):
    """The tier written, else the default tier of the style; `table_text` is the style table's."""
    if answer.tier is not None:
        return answer.tier
    if table_text is None:
        raise UnreadableError(
            f"{STYLES}: missing, and no tier is written: "
            "copy assets/styles.tsv of the skill development-style there"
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


def refuse_older_scripts(root):
    """Stop when a check script of the repository would not find the settings after the move."""
    for name, needed in MOVE_NEEDS.items():
        text = read_optional(root / "scripts/quality" / name)
        if text is not None and needed not in text:
            raise UnreadableError(
                f"scripts/quality/{name}: older than the move: copy the newer one"
            )


def refuse_dropped_keys(text, name):
    """Stop on a key of an old file that no reader takes from it: the move would delete it."""
    for key in table_of(text, name):
        if key not in OLD_KEYS[name]:
            home = next((other for other, keys in OLD_KEYS.items() if key in keys), None)
            reason = f"belongs in {home}" if home else "unknown key"
            raise UnreadableError(f"nothing moved, {name}: {key}: {reason}: take it out first")


def kept(gate):
    """The gate entries to keep: all, but for a lone setup as the default with only a date."""
    if len(gate) == 1 and {**gate[0], "date": None} == {**SETUP_ENTRY, "date": None}:
        return []
    return gate


def table_part(text):
    """The text from its first uncommented table header to its end."""
    header = TABLE_HEADER.search(text or "")
    return text[header.start() :] if header else ""


def compose(answer, old_style, old_profile, styles):
    """The new file's text for the old files' Settings and texts; empty when all is default."""
    defaults = {"style": DEFAULT_STYLE, "archetype": KEYS["archetype"]}
    if styles is not None:
        defaults["tier"] = tier_of(answer._replace(tier=None), styles)
    text = ""
    for key, name in (("style", OLD_STYLE), ("tier", OLD_PROFILE), ("archetype", OLD_PROFILE)):
        value = shown(getattr(answer, key), key, name)
        if value and value != defaults.get(key):
            text += f'{key} = "{value}"\n'
    dropped = answer.gate and not kept(answer.gate)
    for part in ("" if dropped else table_part(old_style), table_part(old_profile)):
        if part:
            text += ("" if text.endswith("\n") or not text else "\n") + "\n" + part
    return text and HEAD + text


def differing(old, new, styles):
    """The name of the first part that the two Settings do not give alike, None when all are."""

    def parts(answer):
        return {
            "style": KEYS["style"] if answer.style is None else answer.style,
            "archetype": KEYS["archetype"] if answer.archetype is None else answer.archetype,
            "tier": answer.tier if styles is None else tier_of(answer, styles),
            "gate": kept(answer.gate),
            "override": answer.override,
        }

    before, after = parts(old), parts(new)
    return next((name for name in before if before[name] != after[name]), None)


def prove_composed(text, old, styles):
    """Stop, before anything is written, unless the text reads as the old files do."""
    try:
        part = differing(old, parse(text or None, None, None), styles)
    except UnreadableError as error:
        raise UnreadableError(f"nothing moved, the new file would not read: {error}") from error
    if part:
        hint = f": write it as [[{part}]] tables" if part in ("gate", "override") else ""
        raise UnreadableError(f"nothing moved, {part} would not read the same in {CONF}{hint}")


def prove_written(root, old, styles, interrupted):
    """Stop, before a delete, unless the file on disk reads as the old files do.

    When an interrupted move has deleted one old file, only the parts of the one left are compared:
    the others stand in the new file alone, and nothing that is deleted now could hold them."""
    new = parse(read_optional(root / CONF), None, None)
    if interrupted and OLD_STYLE not in old.files:
        old = old._replace(style=new.style, gate=new.gate)
    if interrupted and OLD_PROFILE not in old.files:
        old = old._replace(tier=new.tier, archetype=new.archetype, override=new.override)
    part = differing(old, new, styles)
    if part:
        files = " or ".join(old.files)
        raise UnreadableError(
            f"{part} differs between {files} and {CONF}: make them agree, then run move again"
        )


def write_whole(path, text):
    """Write the file in one step: after a crash it is there whole or not at all."""
    beside = path.with_name(path.name + ".tmp")
    try:
        try:
            with beside.open("w", encoding="utf-8", newline="") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())
            os.replace(beside, path)
        finally:
            beside.unlink(missing_ok=True)
    except OSError as error:
        raise UnreadableError(f"{path.name}: cannot write: {error}") from error


def refuse_changed(root, texts):
    """Stop when an old file is no longer the one that was read and proved."""
    for name, text in texts.items():
        if read_optional(root / name, newline="") != text:
            raise UnreadableError(f"{name}: changed during the move, not deleted: run move again")


def delete(path):
    try:
        path.unlink()
    except OSError as error:
        raise UnreadableError(f"{path.name}: cannot delete, run move again: {error}") from error


def move(root):
    """Move the old files into the new one; yields a line per file written or deleted, one when no
    new file is needed, and one per comment left out."""
    root = Path(root)
    old_style = read_optional(root / OLD_STYLE, newline="")
    old_profile = read_optional(root / OLD_PROFILE, newline="")
    old = parse(None, old_style, old_profile)
    if not old.files:
        raise UnreadableError(f"{root}: no old settings file to move")
    if (root / CONF).is_symlink():
        raise UnreadableError(
            f"{CONF}: is a link: delete the link or put a file in its place, then run move again"
        )
    refuse_dropped_keys(old_style, OLD_STYLE)
    refuse_dropped_keys(old_profile, OLD_PROFILE)
    refuse_older_scripts(root)
    styles = read_optional(root / STYLES)
    agents = (read_optional(root / "AGENTS.md") or "").splitlines()
    interrupted = read_optional(root / CONF) is not None
    if not interrupted:
        text = compose(old, old_style, old_profile, styles)
        prove_composed(text, old, styles)
        if text:
            write_whole(root / CONF, text)
            yield f"written: {CONF}"
    prove_written(root, old, styles, interrupted)
    texts = {OLD_STYLE: old_style, OLD_PROFILE: old_profile}
    carried = (read_optional(root / CONF) or "").splitlines()
    comments = [
        f"{name}:{number}: comment not moved: {line.strip()}"
        for name in old.files
        for number, line in enumerate(texts[name].splitlines(), start=1)
        if COMMENT in line and line not in carried
    ]
    for name in old.files:
        refuse_changed(root, texts)  # both before the first delete, the second again before its own
        delete(root / name)
        del texts[name]
        yield f"deleted: {name}"
    if read_optional(root / CONF) is None:
        yield f"not written: {CONF}: every setting is its default, so none is needed"
    yield from comments
    for number, line in enumerate(agents, start=1):
        if OLD_STYLE in line or OLD_PROFILE in line:
            yield f"AGENTS.md:{number}: name {CONF} here: {line.strip()}"


def init(root, styles, **given):
    """Write the first settings file, unless all is default with no decision; gives a line if written.

    `given` holds style, tier, archetype, date and decision (None for none); `styles` is the path of
    the style table."""
    for key, value in given.items():
        shown(value, f"--{key}", "init")
    existing = read(root).files
    if existing:
        raise UnreadableError(f"{existing[0]}: exists: init writes over no settings file")
    table_text = read_optional(Path(styles))
    if table_text is None:
        raise UnreadableError(f"{styles}: no such style table")
    entry = ""
    if given["style"] != DEFAULT_STYLE or given["decision"]:
        entry = f'[[gate]]\noutcome = "setup"\nto = "{given["style"]}"\ndate = "{given["date"]}"\n'
        if given["decision"]:
            entry += f'decision = "{given["decision"]}"\n'
    keys = {key: given[key] for key in ("style", "tier", "archetype")}
    text = compose(parse(entry, None, None)._replace(**keys), entry, None, table_text)
    if not text:
        return []
    write_whole(Path(root) / CONF, text)
    return [f"written: {CONF}"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read, move or start the skillery settings.")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("show", help="print the settings as key=value lines")
    command.add_argument("root")
    command.set_defaults(run=show)
    command = commands.add_parser("move", help="move the two old files into skillery-conf.toml")
    command.add_argument("root", nargs="?", default=".")
    command.set_defaults(run=move)
    command = commands.add_parser("init", help="write the settings that differ from the default")
    command.add_argument("root")
    for option in ("--style", "--tier", "--archetype", "--date", "--styles"):
        command.add_argument(option, required=True)
    command.add_argument("--decision")
    command.set_defaults(run=init)
    args = vars(parser.parse_args(argv))
    del args["command"]
    run = args.pop("run")
    try:
        for line in run(**args):
            print(line)
    except UnreadableError as error:
        print(" ".join(str(error).split()), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
