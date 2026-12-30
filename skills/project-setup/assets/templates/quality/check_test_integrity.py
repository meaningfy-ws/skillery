#!/usr/bin/env python3
"""Check that no test, scenario, contract, gate or source file changed without a decision. Stdlib only.

    python3 scripts/quality/check_test_integrity.py [--settings] [BASE]

With --settings: only ruff.toml and mypy.ini are compared, no suppression count is printed, and of
the open changes only those with a file the branch changed lift.
Compares the working tree (untracked files included) with the merge base of HEAD and BASE
(default origin/develop, else develop). Prints `file:line: what: reason` per finding; a finding is
lifted when a commit message since the merge base, an open change's design.md or evidence/decisions-log.md, or one of
those files of a change the branch archived holds a line with a decision id (DEC-n, D-n or ADR-n)
and the finding's path. A file that is a link or stands under a linked folder lifts nothing.
A file replaced by a link counts as deleted.
The settings (skillery-conf.toml, else the two older files) are compared by the level they give each
row of assurance-tiers.tsv; an override's own decision lifts its row.
Every file under architecture/, and each file a present row of a records table names, is a source file:
`source changed` lifts only from the branch's own lines, the ones it added or archived.
A present row rewritten in a records table, or the page of a present ADR, lifts only by an own line
with the path, the row's id and "wording only". A row whose text changed after its reading, with no
later read_on, is `read-back void`, which no line lifts. A change to architecture/readers.txt also
needs the word "readers" on its line, beside the path.
Exit codes: 0 clean or all lifted, 1 an unlifted finding, 2 the repository or a records table cannot be read.
"""

import ast
import configparser
import csv
import fnmatch
import io
import os
import posixpath
import re
import subprocess
import sys
import tokenize
from collections import Counter
from datetime import date
from pathlib import Path, PurePosixPath

DECISION = re.compile(r"\b(?:DEC|D|ADR)-\d+\b")
K4_GLOBS = ("*.feature", "openspec/specs/*")
K6_NAMES = (
    "mypy.ini",
    "ruff.toml",
    ".ruff.toml",
    ".coveragerc",
    ".importlinter",
    "pytest.ini",
    ".semgrepignore",
    "conftest.py",
)
SETTINGS = ("ruff.toml", "mypy.ini")
K6_PREFIX = "scripts/quality/"
K6_SHARED = ("pyproject.toml", "setup.cfg", "tox.ini")
TOOLS = ("pytest", "coverage", "mypy", "ruff")
INI_TOOL = re.compile(r"(?:tool:)?(pytest$|ruff$|coverage(?=:|$)|mypy(?=-|$))")
SKIP = re.compile(r"\b(skip|skipif|xfail|quarantine)\b")
LINK = re.compile(r"/issues/\d+|#\d+")
RANK = {"off": 0, "advisory": 1, "enforced": 2}
CONF = "skillery-conf.toml"
OLD_STYLE = "development-style.toml"
PROFILE = "quality-profile.toml"
STYLES = "scripts/quality/development-styles.tsv"
STYLE_FIELDS = 3
OVERRIDE = re.compile(r"\s*\[\[\s*override\s*\]\]")
LINK_TEXT = "a link"  # no TOML: a comparison that needs a linked settings file stops
ODD_SHAPE = (ValueError, LookupError, AttributeError, TypeError)
ARCHIVE = "openspec/changes/archive"
SOURCE = "architecture/"
TABLES = "architecture/modules/architecture/examples"
DECISIONS = f"{TABLES}/decisions.csv"
PAGES = "architecture/modules/architecture/pages"
SOURCE_CHANGED = "source changed"
REWRITTEN = "present record rewritten"
VOID = "read-back void"
READERS = "architecture/readers.txt"
READERS_CHANGED = "readers changed"
OWN_ONLY = (SOURCE_CHANGED, REWRITTEN, READERS_CHANGED)
META = ("status", "realised_by", "read_by", "read_on")
WORDING = re.compile(r"\bwording only\b")
REGISTRY = "scripts/quality/assurance-tiers.tsv"
CONTRACTS = ("require", "ensure", "invariant", "model_validator", "field_validator")
SUPPRESSIONS = ("# noqa", "# type: ignore", "# pragma: no cover", "# nosemgrep", "# fermut: ignore")
APPEND = "+"  # the operator of `VAR += targets` in a Makefile
IF_UNSET = "?"  # the operator of `VAR ?= targets` in a Makefile
IGNORE_FAILURE = "-"  # the recipe prefix that ignores a command's failure
SPEC_DEPTH = 4  # openspec/changes/<id>/specs/<more> has more parts than this
CHANGE_DEPTH = 3  # openspec/changes/<id>/<more> has more parts than this
SPECS = "specs"
ARCHIVE_FOLDER = "archive"
PRESENT = "present"
PLANNED = "planned"
DRAFT = "draft"
MAKEFILE = "Makefile"
TESTS_FOLDER = "tests"
SKIPIF_WHICH = re.compile(r"^[^#]*\bskipif\([^#]*\bwhich\(")  # the calls, not words in a comment
PARAMETRIZE = "parametrize"
ARGVALUES = "argvalues"
TEST_FLAG = "__test__"
PYTESTMARK = "pytestmark"
SETTINGS_FLAG = "--settings"


def gate_levels(text):
    """Two {target: level} from the CHECKS and ADVISORY variables of a Makefile text: the targets some
    assignment of the variable holds, and those every one holds (a later one, or another branch)."""
    some, every = {}, {}
    for var, level in (("ADVISORY", "advisory"), ("CHECKS", "enforced")):
        held = []
        for found in re.finditer(
            rf"^ *(?:(?:override|export) +)*{var}[ \t]*([?:+]*)=((?:.*\\\n)*.*)", text, re.M
        ):
            targets = set(found.group(2).replace("\\\n", " ").partition("#")[0].split())
            itself = targets & {f"$({var})", f"${{{var}}}"}
            targets -= itself
            if held and (itself or found.group(1) == APPEND):
                held = [one | targets for one in held]
            elif found.group(1) != IF_UNSET or not held:
                held.append(targets)
        if held:
            some.update(dict.fromkeys(set.union(*held), level))
            every.update(dict.fromkeys(set.intersection(*held), level))
    return some, every


def recipes(text):
    """({target: [the command lines of each of its rules]}, {target: its prerequisites}) of a Makefile text."""
    out, needs, current = {}, {}, []
    for line in text.replace("\\\n", " ").splitlines():
        rule = re.match(r"([^\t#:=][^#:=]*)::?(?!=)([^#]*)", line)
        if rule:
            prerequisites, inline, command = rule.group(2).partition(";")
            current = [command] if inline else []
            for target in rule.group(1).split():
                out.setdefault(target, []).append(current)
                needs.setdefault(target, set()).update(prerequisites.split())
        elif line.startswith("\t"):
            current.append(line)
        elif line.strip() and not re.match(r"\s*(#|(ifn?def|ifn?eq|else|endif)\b)", line):
            current = []
    return out, needs


# a command that always succeeds, with its arguments and a redirection such as `>&2`
SUCCEEDS = r"(?:echo|printf|(?:(?:/usr)?/bin/)?true|exit 0|:)(?:\s(?:[^;&|]|>&)*)?"


def failing(rules):
    """(rules that cannot fail, the commands that can fail, the commands whose failure is ignored)
    of one target; a target with no command in any rule counts as one that cannot fail."""
    idle, live, ignored, bodies = 0, [], [], [rule for rule in rules if rule]
    for rule in bodies:
        before = len(live)
        for line in rule:
            prefix, command = re.match(
                r"([\s@+-]*)(.*)", re.sub(r"'[^']*'|\"[^\"]*\"", "_", line)
            ).groups()
            if not command or re.fullmatch(rf"#.*|{SUCCEEDS}", command):
                continue
            bare = re.sub(rf"\s*(?:\|\||;)\s*{SUCCEEDS}\s*(?:#.*)?$", "", command)
            (ignored if IGNORE_FAILURE in prefix or bare != command else live).append(bare)
        idle += len(live) == before
    return (idle if bodies else 1), live, ignored


def programs(commands):
    """How many of the commands run each program, `uv run` and its options skipped."""
    return Counter(
        re.match(r"(?:uv\s+run\s+(?:-\S+\s+)*)?(\S*)", command).group(1) for command in commands
    )


def neutered(target, old, new):
    """True when a rule of the target can no longer fail, or a command that could fail is now ignored:
    the same command, or one more ignored and one fewer live, in all or of one program.
    A recipe split into new prerequisites, one of which can fail, is not neutered."""
    (rules, needs), (new_rules, new_needs) = old, new
    if not any(new_rules[target]) and any(
        failing(new_rules.get(name, []))[1] for name in new_needs[target] - needs[target]
    ):
        return False
    (idle, live, ignored), (new_idle, new_live, new_ignored) = (
        failing(rules[target]),
        failing(new_rules[target]),
    )
    return (
        new_idle > idle
        or len(new_ignored) > len(ignored)
        and len(new_live) < len(live)
        or bool((set(live) - set(new_live)) & set(new_ignored))
        or bool((programs(live) - programs(new_live)) & (programs(new_ignored) - programs(ignored)))
    )


def line_of(text, pattern):
    return next(
        (n for n, line in enumerate((text or "").splitlines(), 1) if re.search(pattern, line)), 1
    )


def makefile_findings(old, new):
    """K6 Makefile: a target whose level falls (CHECKS > ADVISORY > absent), a gate whose recipe can no
    longer fail, or a lower --cov-fail-under."""
    old, new = ((text or "").replace("\r\n", "\n") for text in (old, new))
    some, every = gate_levels(old)
    lowered = {
        target
        for before, after in zip((some, every), gate_levels(new), strict=False)
        for target, level in before.items()
        if RANK[after.get(target, "off")] < RANK[level]
    }
    found = [
        (line_of(old, rf"(?<![\w-]){re.escape(target)}(?![\w-])"), f"gate lowered: {target}")
        for target in lowered
    ]
    before, after = recipes(old), recipes(new)
    for target in some.keys() & before[0].keys() & after[0].keys():
        if neutered(target, before, after):
            found.append(
                (
                    line_of(new, rf"^(?!\.PHONY)(?:[^\t#:=]*\s)?{re.escape(target)}(?:\s[^:=]*)?:"),
                    f"gate neutered: {target}",
                )
            )
    cov = [
        max(map(int, re.findall(r"--cov-fail-under(?:=|\s+)(\d+)", text)), default=0)
        for text in (old, new)
    ]
    if cov[1] < cov[0]:
        found.append(
            (
                line_of(old, "--cov-fail-under"),
                f"gate lowered: --cov-fail-under {cov[0]} -> {cov[1]}",
            )
        )
    return sorted(found)


def toml_of(text, path):
    """The TOML table of a settings file's text, empty for an absent file."""
    try:
        import tomllib

        return tomllib.loads(text or "")
    except (ImportError, ValueError, RecursionError) as error:
        raise Unreadable(f"{path}: cannot parse") from error


def settings_of(new, old_style, old_profile, styles):
    """(tier, overrides) of the settings files' texts, None for an absent one; styles is the style
    table's text. The rule is skillery_conf.py's, copied because the guard runs alone: tests hold the
    two equal. Where both generations exist, the new file is read."""
    if new is not None:
        style = profile = toml_of(new, CONF)
    else:
        style, profile = toml_of(old_style, OLD_STYLE), toml_of(old_profile, PROFILE)
    tier = profile.get("tier")
    if tier is None:
        if styles is None:
            raise Unreadable(
                f"MISSING: {STYLES}, and no tier is written: "
                "copy assets/styles.tsv of the skill development-style there"
            )
        rows = [line.split("\t") for line in styles.splitlines()]
        defaults = {row[0]: row[2] for row in rows if len(row) == STYLE_FIELDS}
        tier = defaults[style.get("style", "engineered")]
    return tier, profile.get("override", [])


def lowered_rows(before, after, registry, line):
    """K7: a finding for each registry row whose effective level falls between two (tier, overrides);
    an override's decision lifts its row. line(row, overrides) gives the line of a finding."""
    rows = [r.split("\t") for r in registry.splitlines() if r.strip() and not r.startswith("#")]
    sides = []
    for tier, overrides in (before, after):
        col = {"script": 3, "standard": 4, "critical": 5}[tier]
        over = {o["check"]: o for o in overrides}
        sides.append(({r[0]: over[r[0]]["level"] if r[0] in over else r[col] for r in rows}, over))
    (was, _), (now, over) = sides
    return [
        (
            line(row, over),
            f"level lowered: {row} {was[row]} -> {now[row]}",
            (DECISION.search(str(over.get(row, {}).get("decision", ""))) or [None])[0],
        )
        for row in was
        if RANK[now[row]] < RANK[was[row]]
    ]


def tier_written(*texts):
    """Whether each of these quality-profile.toml texts has a tier line."""
    return all(toml_of(text, PROFILE).get("tier") is not None for text in texts)


def profile_findings(old, new, registry):
    """An edited quality-profile.toml; settings_findings has one that is added or deleted, or has no
    tier on a side."""
    if old is None or new is None:
        return []
    if registry is None:
        raise Unreadable(f"MISSING: {REGISTRY}")
    if not tier_written(old, new):
        return []

    def line(row, over):
        return line_of(new, rf'"{row}"' if row in over else "^tier")

    try:
        before, after = (
            (table["tier"], table.get("override", []))
            for table in (toml_of(text, PROFILE) for text in (old, new))
        )
        return lowered_rows(before, after, registry, line)
    except ODD_SHAPE as error:
        raise Unreadable(f"{PROFILE}: cannot parse") from error


def settings_findings(path, before, after, registry, styles):
    """What the settings of the tree lower; before and after are the three texts settings_of takes. A
    finding is on the row's [[override]] header in the tree's text of path, else on line 1."""
    text = {CONF: after[0], PROFILE: after[2]}.get(path) or ""
    headers = [n for n, row in enumerate(text.splitlines(), 1) if OVERRIDE.match(row)]
    try:
        was, now = (settings_of(*texts, styles=styles) for texts in (before, after))
        checks = [override["check"] for override in now[1]]
        lines = dict(zip(checks, headers, strict=False))
        return sorted(lowered_rows(was, now, registry, lambda row, _over: lines.get(row, 1)))
    except ODD_SHAPE as error:
        raise Unreadable(f"{path}: cannot parse") from error


def tool_tables(path, text):
    """{tool: its tables} of the test, coverage, type and lint tools in a pyproject.toml, setup.cfg or tox.ini;
    None when it cannot be parsed."""
    try:
        if path.endswith(".toml"):
            import tomllib

            held = tomllib.loads(text).get("tool", {})
            return {tool: held[tool] for tool in TOOLS if tool in held}
        parser = configparser.ConfigParser(strict=False, interpolation=None)
        parser.read_string(text)
        found = {}
        for name in parser.sections():
            tool = INI_TOOL.match(name)
            if tool:
                found.setdefault(tool.group(1), {})[name] = dict(parser[name])
        return found
    except (ImportError, ValueError, AttributeError, TypeError, configparser.Error):
        return None


def tool_findings(path, old, new):
    """K6 shared config: a table of a gate's tool that differs; the rest of the file is no gate."""
    before, after = tool_tables(path, old or ""), tool_tables(path, new or "")
    if before is None or after is None:
        return [(1, "gate config changed: cannot parse")]
    return sorted(
        (
            line_of(new, rf"^\s*\[+\s*(?:tool\s*[.:]\s*)?[\"']?{tool}\b"),
            f"gate config changed: {tool}",
        )
        for tool in TOOLS
        if before.get(tool) != after.get(tool)
    )


def open_change_spec(path):
    """True for openspec/changes/<id>/specs/<more>, <id> not archive: archived copies are history."""
    parts = PurePosixPath(path).parts
    return (
        len(parts) > SPEC_DEPTH
        and parts[:2] == ("openspec", "changes")
        and parts[3] == SPECS
        and parts[2] != ARCHIVE_FOLDER
    )


def first_difference(old, new):
    """The first line of new that differs from old; 1 when the file is deleted."""
    if new is None:
        return 1
    before, after = (old or "").splitlines(), new.splitlines()
    return next(
        (i for i, (a, b) in enumerate(zip(before, after, strict=False), 1) if a != b),
        min(len(before), len(after)) + 1,
    )


def table(text):
    """(header, [(line, {column: cell})]) of a records table; None when it cannot be parsed or has
    no id or status column."""
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    rows = []
    try:
        header = next(reader, [])
        start = reader.line_num + 1
        for record in reader:
            if record:
                rows.append((start, dict(zip(header, record, strict=False))))
            start = reader.line_num + 1
    except csv.Error:
        return None
    return (header, rows) if {"id", "status"} <= set(header) else None


def named_files(tables):
    """The files the file cells of the present rows name, in every table but decisions.csv."""
    return {
        posixpath.normpath(row["file"])
        for path, (_header, rows) in tables.items()
        if path != DECISIONS
        for _line, row in rows
        if row.get("status") == PRESENT
        and row.get("file")
        and not row["file"].startswith("https://")
    }


def rows_by_id(rows):
    out = {}
    for line, row in rows:
        out.setdefault(row.get("id"), []).append((line, row))
    return out


def present_pages(tables):
    """{page file: id} of the present rows of decisions.csv whose file cell names a file."""
    _header, rows = tables.get(DECISIONS, ([], []))
    return {
        posixpath.normpath(f"{PAGES}/{row['file']}"): row.get("id")
        for _line, row in rows
        if row.get("status") == PRESENT
        and row.get("file")
        and not row["file"].startswith("https://")
    }


def iso_date(cell):
    try:
        return date.fromisoformat(cell or "")
    except ValueError:
        return None


def rewritten_rows(path, before, after, archived, text):
    """[(line, what)] for each present base record of the table that the tree rewrites."""
    found = []
    for ident, was in before.items():
        held = [line for line, row in was if row.get("status") == PRESENT]
        if not held:
            continue
        allowed = {
            text(row)
            for _line, row in was
            if row.get("status") == PRESENT
            or row.get("status") == PLANNED
            and row.get("realised_by") in archived
        }
        now = after.get(ident, [])
        present = [(line, row) for line, row in now if row.get("status") == PRESENT]
        if present:
            line = next((line for line, row in present if text(row) not in allowed), None)
        elif now:
            line = now[0][0]
        else:
            line = held[0] if path == DECISIONS else None
        if line is not None:
            found.append((line, f"{REWRITTEN}: {ident}"))
    return found


def void_rows(before, after, text):
    """[(line, what)] for each tree row whose text is not one that was read, and not read since."""
    found = []
    for ident, now in after.items():
        present_now = any(row.get("status") == PRESENT for _line, row in now)
        for line, row in now:
            # A present reading does not count for a row that is not present, beside a present one.
            read = [
                (day, was)
                for _line, was in before.get(ident, [])
                if (day := iso_date(was.get("read_on")))
                and not (
                    present_now and was.get("status") == PRESENT and row.get("status") != PRESENT
                )
            ]
            if not read or text(row) in [text(was) for _day, was in read]:
                continue
            if row.get("status") == DRAFT and not row.get("read_on"):
                continue
            day = iso_date(row.get("read_on"))
            if not day or day <= max(last for last, _was in read):
                found.append((line, f"{VOID}: {ident}"))
    return found


def record_findings(path, old, new, archived, pages):
    """The present records the tree rewrites and the readings it voids: [(line, what)]. archived holds
    the ids of the archived changes; pages is {page file: id} of the present ADRs of the base."""
    if old != new and path == READERS:
        return [(first_difference(old, new), READERS_CHANGED)]
    if old == new or old is None:
        return []
    if path in pages:
        return [(first_difference(old, new), f"{REWRITTEN}: {pages[path]}")]
    if not path.endswith(".csv") or PurePosixPath(path).parent.as_posix() != TABLES:
        return []
    base = table(old)
    if not base:
        return []
    tree = table(new) if new is not None else (base[0], [])
    if not tree:
        raise Unreadable(f"{path}: cannot parse")
    columns = [column for column in base[0] if column not in META]

    def text(row):
        return tuple(row.get(column, "") for column in columns)

    before, after = rows_by_id(base[1]), rows_by_id(tree[1])
    return sorted(
        rewritten_rows(path, before, after, archived, text) + void_rows(before, after, text)
    )


def findings(path, old, new, registry=None, named=()):
    """Return [(line, what)] for one path; old and new are its text, or None when absent."""
    if old == new:
        return []
    if path.startswith(SOURCE) or path in named:
        return [(first_difference(old, new), SOURCE_CHANGED)]
    if path == MAKEFILE:
        return makefile_findings(old, new)
    if path == PROFILE:
        return profile_findings(old, new, registry)
    if PurePosixPath(path).name in K6_SHARED:
        return tool_findings(path, old, new)
    if any(fnmatch.fnmatchcase(path, glob) for glob in K4_GLOBS) or open_change_spec(path):
        what = "scenario or spec changed"
    elif PurePosixPath(path).name in K6_NAMES or path.startswith(K6_PREFIX):
        what = "gate config changed"
    elif TESTS_FOLDER in PurePosixPath(path).parts[:-1] and re.fullmatch(
        r"test_.*\.py|.*_test\.py", PurePosixPath(path).name
    ):
        return sorted(
            test_findings(path, old, new)
            + [
                (n, "skip without issue link")
                for n, text in added(old, new)
                if SKIP.search(text) and not LINK.search(text) and not SKIPIF_WHICH.search(text)
            ]
        )
    elif path.endswith(".py"):
        return contract_findings(path, old, new)
    else:
        return []
    return [(first_difference(old, new), what)]


def added(old, new):
    """Return [(line number, text)] of the lines of new that old does not hold (as a multiset)."""
    left = Counter((old or "").splitlines())
    out = []
    for number, text in enumerate((new or "").splitlines(), 1):
        if left[text] > 0:
            left[text] -= 1
        else:
            out.append((number, text))
    return out


def suppressions(old, new):
    return sum(text.count(marker) for _n, text in added(old, new) for marker in SUPPRESSIONS)


def parse(path, text):
    try:
        return ast.parse(text)
    except SyntaxError as error:
        raise Unreadable(f"{path}:{error.lineno or 1}: cannot parse") from error


def statements(body, under=()):
    """Yield (statement, the conditions it stands under) of a body and of its if, try and with blocks.
    A try with a handler and a with are conditions too: both can swallow what stops the statement."""
    for node in body:
        yield node, under
        if isinstance(node, ast.If):
            conditions, orelse = under, [node]
            while len(orelse) == 1 and isinstance(
                orelse[0], ast.If
            ):  # a loop: an elif chain can be long
                branch = orelse[0]
                test, orelse = ast.unparse(branch.test), branch.orelse
                yield from statements(branch.body, (*conditions, test))
                conditions = (*conditions, f"not {test}")
            yield from statements(orelse, conditions)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            yield from statements(
                node.body, (*under, *(f"with {ast.unparse(item)}" for item in node.items))
            )
        elif hasattr(node, "handlers"):
            yield from statements(
                node.body + node.orelse, (*under, "try") if node.handlers else under
            )
            yield from statements(node.finalbody, under)
            for handler in node.handlers:
                yield from statements(handler.body, (*under, "except"))


def contracts_of(path, text, scope="", under=()):
    """Return {(qualname, unparsed decorator, conditions): line} of the contract decorators of one file."""
    found = {}
    for node, conditions in statements(
        (parse(path, text) if isinstance(text, str) else text).body, under
    ):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = scope + node.name
            for dec in node.decorator_list:
                head = dec.func if isinstance(dec, ast.Call) else dec
                if getattr(head, "attr", getattr(head, "id", "")).endswith(CONTRACTS):
                    found[(name, ast.unparse(dec), conditions)] = dec.lineno
            found.update(contracts_of(path, node, name + ".", conditions))
    return found


def contract_findings(path, old, new):
    """K5: a contract decorator of the base absent in the tree, keyed by qualname and its text; one
    that now stands under another condition is absent, one under none any more is not."""
    after = contracts_of(path, new) if new is not None else {}
    return sorted(
        (line, f"contract removed or changed: {name}")
        for (name, dec, under), line in (contracts_of(path, old) if old is not None else {}).items()
        if (name, dec, under) not in after and (name, dec, ()) not in after
    )


def assigned(node):
    """{name: value} of the names a statement binds or deletes; the value is None when it has none."""
    if isinstance(node, ast.Assign):
        return {target.id: node.value for target in node.targets if isinstance(target, ast.Name)}
    if isinstance(node, ast.AnnAssign) and node.value and isinstance(node.target, ast.Name):
        return {node.target.id: node.value}
    if isinstance(node, ast.Delete):
        return {target.id: None for target in node.targets if isinstance(target, ast.Name)}
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return {alias.asname or alias.name: None for alias in node.names}
    return {}


def is_parametrize(call):
    """True for a call of `parametrize`, by its full path or as a name of its own."""
    return PARAMETRIZE in (getattr(call.func, "attr", ""), getattr(call.func, "id", ""))


def without_cases(marks, values):
    """True when a parametrize among the marks has an empty list of cases, literal or by a name in values."""
    for mark in marks:
        if isinstance(mark, ast.Call) and is_parametrize(mark):
            cases = next((word.value for word in mark.keywords if word.arg == ARGVALUES), None) or (
                mark.args[1] if len(mark.args) > 1 else None
            )
            cases = values.get(cases.id) if isinstance(cases, ast.Name) else cases
            if (
                isinstance(cases, (ast.List, ast.Tuple))
                and not cases.elts
                or isinstance(cases, ast.Call)
                and getattr(cases.func, "id", "") in ("list", "tuple", "set")
                and not cases.args
            ):
                return True
    return False


def _bindings(tree):
    """Return how often each name of one parsed file is bound or may be changed."""
    bindings = Counter()
    for node in ast.walk(
        tree
    ):  # a list bound twice, or filled after its assignment, is not known to be empty
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bindings[node.id] += 1
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bindings.update(assigned(node).keys())
        elif isinstance(node, (ast.Attribute, ast.Subscript)):
            bindings[getattr(node.value, "id", None)] += 2
        elif isinstance(node, ast.Call) and not is_parametrize(node):
            bindings.update({getattr(arg, "id", None): 2 for arg in node.args})
    return bindings


def tests_of(path, text):
    """Return {(qualname, conditions): (line, assertion count, without cases)} of the test functions of
    one parsed file; a name that is bound to something else later is no test."""
    tree = parse(path, text)
    values = {
        name: value
        for node, _under in statements(tree.body)
        for name, value in assigned(node).items()
    }
    bindings = _bindings(tree)
    values = {name: value for name, value in values.items() if bindings[name] == 1}
    tests = {}

    def collect(body, prefix, under, empty):
        nodes = list(statements(body, under))
        bound = [
            (name, value)
            for node, conditions in nodes
            if conditions == under
            for name, value in assigned(node).items()
        ]
        if any(
            name == TEST_FLAG and getattr(value, "value", None) is False for name, value in bound
        ):
            return
        empty = empty or any(
            name == PYTESTMARK and without_cases(getattr(value, "elts", [value]), values)
            for name, value in bound
        )
        for node, conditions in nodes:
            for name, value in assigned(node).items():
                if value and any(getattr(part, "id", "") == name for part in ast.walk(value)):
                    continue  # wrapped, as a decorator does
                for key in [
                    key
                    for key in tests
                    if f"{key[0]}.".startswith(f"{prefix}{name}.")
                    and key[1][: len(conditions)] == conditions
                ]:
                    del tests[key]
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith(
                "test_"
            ):
                tests[(prefix + node.name, conditions)] = (
                    node.lineno,
                    sum(assertions(n) for n in ast.walk(node)),
                    empty or without_cases(node.decorator_list, values),
                )
            elif not prefix and isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
                collect(
                    node.body,
                    node.name + ".",
                    conditions,
                    empty or without_cases(node.decorator_list, values),
                )

    collect(tree.body, "", (), False)
    return tests


def assertions(node):
    if isinstance(node, ast.Assert):
        return 1
    if isinstance(node, ast.Call):
        name = getattr(node.func, "attr", getattr(node.func, "id", ""))
        return name.startswith("assert")
    if isinstance(node, (ast.With, ast.AsyncWith)):
        names = (
            getattr(i.context_expr.func, "attr", getattr(i.context_expr.func, "id", ""))
            for i in node.items
            if isinstance(i.context_expr, ast.Call)
        )
        return sum(name in ("raises", "warns") for name in names)
    return 0


def test_findings(path, old, new):
    """K1 and K2: a base test absent in the tree, newly under a condition, without cases, or with fewer
    assertions."""
    before = tests_of(path, old) if old is not None else {}
    after = tests_of(path, new) if new is not None else {}
    found = []
    for (name, under), (line, count, empty) in before.items():
        now = after.get((name, under)) or after.get((name, ()))
        if not now:
            moved = next((test[0] for key, test in after.items() if key[0] == name), None)
            found.append(
                (moved, f"test now conditional: {name}")
                if moved
                else (line, f"test removed: {name}")
            )
            continue
        if now[1] < count:
            found.append((now[0], f"assertions {count} -> {now[1]}: {name}"))
        if now[2] and not empty:
            found.append((now[0], f"test without cases: {name}"))
    return sorted(found)


def holds(text, path):
    """The path as a whole token: not inside a longer path or file name."""
    return re.search(rf"(?<![\w/.-]){re.escape(path)}(?![\w/-]|\.\w)", text) is not None


def decode(data):
    """Text of a file by its PEP 263 coding, else latin-1, so no byte string is unreadable."""
    try:
        return data.decode(tokenize.detect_encoding(io.BytesIO(data).readline)[0])
    except (SyntaxError, UnicodeDecodeError, LookupError):
        return data.decode("latin-1")


def decision(text, path, what):
    """The decision id of a line that lifts this finding, or None. A rewritten record also needs its
    id and "wording only", and its own id is no decision id."""
    kind, _, ident = what.partition(": ")
    if kind == VOID or not holds(text, path):
        return None
    if kind == REWRITTEN and not (holds(text, ident) and WORDING.search(text)):
        return None
    if what == READERS_CHANGED and not re.search(r"\breaders\b", text.replace(path, " ")):
        return None
    return next(
        (found for found in DECISION.findall(text) if kind != REWRITTEN or found != ident), None
    )


def reason(what):
    """What to do about a finding that no line lifts."""
    kind, _, ident = what.partition(": ")
    if kind == REWRITTEN:
        return f'plan a row beside it, or name this path, {ident} and "wording only" in one decision line'
    if kind == VOID:
        return "read it again and set a later read_on; a draft may empty it"
    if what == READERS_CHANGED:
        return 'no decision line names this path and "readers"'
    return "no decision line names this path"


def lift(found, lines, own=()):
    """Per finding (path, line, what[, given id]): the given id, else the decision id of the first line
    that lifts it. A source or record finding lifts from own, the branch's own lines; any other from
    lines."""
    return [
        (given or [None])[0]
        or next(
            (
                ident
                for text in (own if what.partition(": ")[0] in OWN_ONLY else lines)
                if (ident := decision(text, path, what))
            ),
            None,
        )
        for path, _line, what, *given in found
    ]


class UnreadableError(Exception):
    pass


Unreadable = UnreadableError  # the name before the rename, kept for check_fit.py


def git(*args, check=True):
    try:
        done = subprocess.run(["git", *args], capture_output=True)
    except OSError as error:
        raise Unreadable("cannot read: not a git repository") from error
    if check and done.returncode:
        raise Unreadable("cannot read: " + done.stderr.decode(errors="replace").strip())
    return done


def default_base():
    """origin/develop where it exists, as nothing moves the local develop of a worktree; else develop."""
    known = git("rev-parse", "--verify", "--quiet", "refs/remotes/origin/develop", check=False)
    return "develop" if known.returncode else "origin/develop"


def base_names(mb, folder, *args):
    """The paths directly under folder at the merge base, from the repository root."""
    shown = git("ls-tree", "--full-tree", "--name-only", "-z", *args, mb, "--", f"{folder}/")
    return [name for name in shown.stdout.decode(errors="replace").split("\0") if name]


def base_tables(mb):
    """{path: table} of every records table at the merge base that can be read."""
    tables = {}
    for path in base_names(mb, TABLES):
        if path.endswith(".csv"):
            parsed = table(decode(git("show", f"{mb}:{path}").stdout))
            if parsed:
                tables[path] = parsed
    return tables


def plain_file(top, path):
    """True for a file that is no link and stands under no linked folder of the repository."""
    return path.is_file() and path.resolve() == top.resolve() / path.relative_to(top)


def decision_lines(top, mb, changes=None):
    """Return (own, all) lines that can lift. Own: the commit messages since the merge base, the lines
    the branch added to an open change's files, and both files of each change it archived. All: own
    plus both files of every open change, or of the open changes whose ids are given."""
    own = (
        git("log", "--reverse", "--format=%B", f"{mb}..HEAD")
        .stdout.decode(errors="replace")
        .splitlines()
    )
    opened = []
    old_archive = set(base_names(mb, ARCHIVE, "-d"))
    for name in ("design.md", "evidence/decisions-log.md"):
        for p in sorted(top.glob(f"openspec/changes/*/{name}")):
            path = p.relative_to(top).as_posix()
            if ARCHIVE_FOLDER in p.relative_to(top).parts or not plain_file(top, p):
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            shown = git("show", f"{mb}:{path}", check=False)
            if changes is None or p.relative_to(top).parts[2] in changes:
                opened += text.splitlines()
            own += [line for _n, line in added(shown.stdout.decode(errors="replace"), text)]
        for p in sorted(top.glob(f"{ARCHIVE}/*/{name}")):
            archived_before = f"{ARCHIVE}/{p.relative_to(top).parts[3]}" in old_archive
            if not archived_before and plain_file(top, p):
                own += p.read_text(encoding="utf-8", errors="replace").splitlines()
    return own, own + opened


def base_text(mb, path):
    """The text of a file at the merge base, None when absent; read as the tree's texts are."""
    shown = git("show", f"{mb}:{path}", check=False)
    return None if shown.returncode else shown.stdout.decode("utf-8", "replace")


def tree_text(top, path):
    """The text of a file of the tree, None when absent. A link is not followed: its target can
    change later on a path no rule watches."""
    if (top / path).is_symlink():
        return LINK_TEXT
    try:
        is_file = (top / path).is_file()
        return (top / path).read_text(encoding="utf-8", errors="replace") if is_file else None
    except OSError as error:
        raise Unreadable(f"cannot read: {path}: {error}") from error


def compared_settings(top, mb, paths, registry):
    """{path: findings} of the settings of both sides, on one path so that no row is found twice: the
    new file when the branch changes it, else an old profile it adds or deletes, else the old style
    file; profile_findings has an edited old profile with a tier on both sides. Empty when no tier
    applied at the merge base, which held neither a registry nor a profile the branch edits; a
    registry the branch deletes is a finding of its own."""
    names = (CONF, OLD_STYLE, PROFILE)
    if not set(names) & set(paths) or registry is None:
        return {}
    before = [base_text(mb, name) for name in names]
    after = [tree_text(top, name) for name in names]
    edited = before[2] != after[2] and before[2] is not None and after[2] not in (None, LINK_TEXT)
    if base_text(mb, REGISTRY) is None and not edited:
        return {}
    if CONF in paths and before[0] != after[0]:
        path = CONF
    elif PROFILE in paths and before[2] != after[2]:
        if edited and tier_written(before[2], after[2]):
            return {}
        path = PROFILE
    elif OLD_STYLE in paths:
        path = OLD_STYLE
    else:
        return {}
    return {path: settings_findings(path, before, after, registry, tree_text(top, STYLES))}


def read(base, settings=False):
    """Return (found, own lines, all lines, suppressions); found is [(path, line, what)] sorted by
    path, then line. With settings, only the settings files are compared, and of the open changes
    only those with a file the branch changed give lines."""
    if git("rev-parse", "--show-toplevel", check=False).returncode:
        raise Unreadable("cannot read: not a git repository")
    top = Path(git("rev-parse", "--show-toplevel").stdout.decode().strip())
    if base.startswith("-"):
        raise Unreadable(f"cannot read: the base {base} is an option, not a branch or commit")
    merge_base = git("merge-base", "HEAD", base, check=False)
    if merge_base.returncode:
        raise Unreadable(f"cannot read: no merge base of HEAD and {base}")
    mb = merge_base.stdout.decode().strip()
    names = (
        git("diff", "--name-only", "--no-renames", "-z", mb).stdout
        + b"\0"
        + git("-C", str(top), "ls-files", "--others", "--exclude-standard", "-z").stdout
    )
    found, count = [], 0
    tiers = top / REGISTRY
    registry = tiers.read_text(encoding="utf-8", errors="replace") if tiers.is_file() else None
    tables = base_tables(mb)
    named, pages = named_files(tables), present_pages(tables)
    archived = {
        re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p.name) for p in top.glob(f"{ARCHIVE}/*") if p.is_dir()
    }
    paths = sorted({n.decode("utf-8", "surrogateescape") for n in names.split(b"\0") if n})
    changes = None
    if settings:
        changes = {
            parts[2]
            for parts in (PurePosixPath(path).parts for path in paths)
            if len(parts) > CHANGE_DEPTH and parts[:2] == ("openspec", "changes")
        }
        paths = [path for path in paths if PurePosixPath(path).name in SETTINGS]
    compared = compared_settings(top, mb, paths, registry)
    for path in paths:
        shown = git("show", f"{mb}:{path}", check=False)
        old = None if shown.returncode else decode(shown.stdout)
        # A link, of the file or of a folder above it, does not stand for the file the base held.
        linked = old is not None and os.path.realpath(top / path) != str(
            Path(os.path.realpath(top), path)
        )
        try:
            new = (
                decode((top / path).read_bytes()) if (top / path).is_file() and not linked else None
            )
        except OSError as error:
            raise Unreadable(f"cannot read: {path}: {error}") from error
        try:
            on_path = findings(path, old, new, registry, named) + record_findings(
                path, old, new, archived, pages
            )
        except (RecursionError, MemoryError) as error:
            raise Unreadable(f"{path}: cannot parse") from error
        shown_path = path.encode("utf-8", "surrogateescape").decode("utf-8", "replace")
        found += [(shown_path, *item) for item in on_path + compared.get(path, [])]
        count += suppressions(old, new)
    return (found, *decision_lines(top, mb, changes), count)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    settings = SETTINGS_FLAG in args
    args = [arg for arg in args if arg != SETTINGS_FLAG]
    try:
        found, own, lines, count = read(args[0] if args else default_base(), settings)
    except Unreadable as error:
        print(error, file=sys.stderr)
        return 2
    unlifted = 0
    for (path, line, what, *_), ident in zip(found, lift(found, lines, own), strict=False):
        unlifted += ident is None
        print(f"{path}:{line}: {what}: " + (f"lifted by {ident}" if ident else reason(what)))
    if count and not settings:
        print(f"suppressions added: {count}")
    return 1 if unlifted else 0


if __name__ == "__main__":
    sys.exit(main())
