#!/usr/bin/env python3
"""Check that no test, scenario, contract, gate or source file changed without a decision. Stdlib only.

    python3 scripts/quality/check_test_integrity.py [BASE]

Compares the working tree (untracked files included) with the merge base of HEAD and BASE
(default develop). Prints `file:line: what: reason` per finding; a finding is lifted when a commit
message since the merge base, an open change's design.md or evidence/decisions-log.md, or one of
those files of a change the branch archived holds a line with a decision id (DEC-n, D-n or ADR-n)
and the finding's path.
Every file under architecture/, and each file a present row of a records table names, is a source file:
`source changed` lifts only from the branch's own lines, the ones it added or archived.
A present row rewritten in a records table, or the page of a present ADR, lifts only by an own line
with the path, the row's id and "wording only". A row whose text changed after its reading, with no
later read_on, is `read-back void`, which no line lifts. A change to architecture/readers.txt also
needs the word "readers" on its line, beside the path.
Exit codes: 0 clean or all lifted, 1 an unlifted finding, 2 the repository or a records table cannot be read.
"""
import ast
import csv
import fnmatch
import io
import posixpath
import re
import subprocess
import sys
import tokenize
from collections import Counter
from datetime import date
from pathlib import Path, PurePosixPath

DEFAULT_BASE = "develop"
DECISION = re.compile(r"\b(?:DEC|D|ADR)-\d+\b")
K4_GLOBS = ("*.feature", "openspec/specs/*")
K6_NAMES = ("mypy.ini", "ruff.toml", ".coveragerc", ".importlinter", "pytest.ini", ".semgrepignore", "conftest.py")
K6_PREFIX = "scripts/quality/"
SKIP = re.compile(r"\b(skip|skipif|xfail|quarantine)\b")
LINK = re.compile(r"/issues/\d+|#\d+")
RANK = {"off": 0, "advisory": 1, "enforced": 2}
PROFILE = "quality-profile.toml"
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


def gate_levels(text):
    """{target: level} from the CHECKS and ADVISORY variables of a Makefile text."""
    out = {}
    for var, level in (("ADVISORY", "advisory"), ("CHECKS", "enforced")):
        for found in re.finditer(rf"^{var}\s*[?:+]*=((?:.*\\\n)*.*)", text or "", re.M):
            out.update({target: level for target in found.group(1).replace("\\\n", " ").split()})
    return out


def line_of(text, pattern):
    return next((n for n, line in enumerate((text or "").splitlines(), 1) if re.search(pattern, line)), 1)


def makefile_findings(old, new):
    """K6 Makefile: a target whose level falls (CHECKS > ADVISORY > absent) or a lower --cov-fail-under."""
    before, after = gate_levels(old), gate_levels(new)
    found = [(line_of(old, rf"(?<![\w-]){re.escape(target)}(?![\w-])"), f"gate lowered: {target}")
             for target, level in before.items() if RANK[after.get(target, "off")] < RANK[level]]
    cov = [max(map(int, re.findall(r"--cov-fail-under=(\d+)", text or "")), default=0) for text in (old, new)]
    if cov[1] < cov[0]:
        found.append((line_of(old, "--cov-fail-under"), f"gate lowered: --cov-fail-under {cov[0]} -> {cov[1]}"))
    return sorted(found)


def profile_findings(old, new, registry):
    """K7: a registry row whose effective level falls; an override's decision lifts its row."""
    if old is None:
        return []
    if new is None:
        return [(1, "level lowered: profile deleted")]
    if registry is None:
        raise Unreadable(f"MISSING: {REGISTRY}")
    try:
        import tomllib
        rows = [r.split("\t") for r in registry.splitlines() if r.strip() and not r.startswith("#")]
        levels = []
        for text in (old, new):
            profile = tomllib.loads(text)
            col = {"script": 3, "standard": 4, "critical": 5}[profile["tier"]]
            over = {o["check"]: o for o in profile.get("override", [])}
            levels.append(({r[0]: over[r[0]]["level"] if r[0] in over else r[col] for r in rows}, over))
        (before, _), (after, over) = levels
        return [(line_of(new, rf'"{row}"') if row in over else line_of(new, "^tier"),
                 f"level lowered: {row} {before[row]} -> {after[row]}",
                 (DECISION.search(str(over.get(row, {}).get("decision", ""))) or [None])[0])
                for row in before if RANK[after[row]] < RANK[before[row]]]
    except (ImportError, ValueError, LookupError, AttributeError) as error:
        raise Unreadable(f"{PROFILE}: cannot parse") from error


def open_change_spec(path):
    """True for openspec/changes/<id>/specs/<more>, <id> not archive: archived copies are history."""
    parts = PurePosixPath(path).parts
    return len(parts) > 4 and parts[:2] == ("openspec", "changes") and parts[3] == "specs" and parts[2] != "archive"


def first_difference(old, new):
    """The first line of new that differs from old; 1 when the file is deleted."""
    if new is None:
        return 1
    before, after = (old or "").splitlines(), new.splitlines()
    return next((i for i, (a, b) in enumerate(zip(before, after), 1) if a != b), min(len(before), len(after)) + 1)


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
                rows.append((start, dict(zip(header, record))))
            start = reader.line_num + 1
    except csv.Error:
        return None
    return (header, rows) if {"id", "status"} <= set(header) else None


def named_files(tables):
    """The files the file cells of the present rows name, in every table but decisions.csv."""
    return {posixpath.normpath(row["file"])
            for path, (_header, rows) in tables.items() if path != DECISIONS
            for _line, row in rows
            if row.get("status") == "present" and row.get("file") and not row["file"].startswith("https://")}


def rows_by_id(rows):
    out = {}
    for line, row in rows:
        out.setdefault(row.get("id"), []).append((line, row))
    return out


def present_pages(tables):
    """{page file: id} of the present rows of decisions.csv whose file cell names a file."""
    _header, rows = tables.get(DECISIONS, ([], []))
    return {posixpath.normpath(f"{PAGES}/{row['file']}"): row.get("id") for _line, row in rows
            if row.get("status") == "present" and row.get("file") and not row["file"].startswith("https://")}


def iso_date(cell):
    try:
        return date.fromisoformat(cell or "")
    except ValueError:
        return None


def rewritten_rows(path, before, after, archived, text):
    """[(line, what)] for each present base record of the table that the tree rewrites."""
    found = []
    for ident, was in before.items():
        held = [line for line, row in was if row.get("status") == "present"]
        if not held:
            continue
        allowed = {text(row) for _line, row in was if row.get("status") == "present"
                   or row.get("status") == "planned" and row.get("realised_by") in archived}
        now = after.get(ident, [])
        present = [(line, row) for line, row in now if row.get("status") == "present"]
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
        present_now = any(row.get("status") == "present" for _line, row in now)
        for line, row in now:
            # A present reading does not count for a row that is not present, beside a present one.
            read = [(day, was) for _line, was in before.get(ident, []) if (day := iso_date(was.get("read_on")))
                    and not (present_now and was.get("status") == "present" and row.get("status") != "present")]
            if not read or text(row) in [text(was) for _day, was in read]:
                continue
            if row.get("status") == "draft" and not row.get("read_on"):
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
    return sorted(rewritten_rows(path, before, after, archived, text) + void_rows(before, after, text))


def findings(path, old, new, registry=None, named=()):
    """Return [(line, what)] for one path; old and new are its text, or None when absent."""
    if old == new:
        return []
    if path.startswith(SOURCE) or path in named:
        return [(first_difference(old, new), SOURCE_CHANGED)]
    if path == "Makefile":
        return makefile_findings(old, new)
    if path == PROFILE:
        return profile_findings(old, new, registry)
    if any(fnmatch.fnmatchcase(path, glob) for glob in K4_GLOBS) or open_change_spec(path):
        what = "scenario or spec changed"
    elif PurePosixPath(path).name in K6_NAMES or path.startswith(K6_PREFIX):
        what = "gate config changed"
    elif path.startswith("tests/") and fnmatch.fnmatchcase(PurePosixPath(path).name, "test_*.py") \
            or fnmatch.fnmatchcase(path, "tests/*_test.py"):
        return sorted(test_findings(path, old, new) + [
            (n, "skip without issue link") for n, text in added(old, new)
            if SKIP.search(text) and not LINK.search(text) and not ("skipif" in text and "which(" in text)])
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


def contracts_of(path, text, scope=""):
    """Return {(qualname, unparsed decorator): line} of the contract decorators of one file."""
    found = {}
    nodes = [parse(path, text)] if isinstance(text, str) else [text]
    for node in ast.iter_child_nodes(nodes[0]):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = scope + node.name
            for dec in node.decorator_list:
                head = dec.func if isinstance(dec, ast.Call) else dec
                if getattr(head, "attr", getattr(head, "id", "")).endswith(CONTRACTS):
                    found[(name, ast.unparse(dec))] = dec.lineno
            found.update(contracts_of(path, node, name + "."))
    return found


def contract_findings(path, old, new):
    """K5: a contract decorator of the base absent in the tree, keyed by qualname and its text."""
    after = contracts_of(path, new) if new is not None else {}
    return sorted((line, f"contract removed or changed: {name}")
                  for (name, dec), line in (contracts_of(path, old) if old is not None else {}).items()
                  if (name, dec) not in after)


def tests_of(path, text):
    """Return {qualname: (line, assertion count)} of the test functions of one parsed file."""
    tree = parse(path, text)
    tests = {}
    for node in tree.body:
        cls = isinstance(node, ast.ClassDef) and node.name.startswith("Test")
        prefix = node.name + "." if cls else ""
        for fn in node.body if cls else [node]:
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name.startswith("test_"):
                tests[prefix + fn.name] = (fn.lineno, sum(assertions(n) for n in ast.walk(fn)))
    return tests


def assertions(node):
    if isinstance(node, ast.Assert):
        return 1
    if isinstance(node, ast.Call):
        name = getattr(node.func, "attr", getattr(node.func, "id", ""))
        return name.startswith("assert")
    if isinstance(node, (ast.With, ast.AsyncWith)):
        names = (getattr(i.context_expr.func, "attr", getattr(i.context_expr.func, "id", ""))
                 for i in node.items if isinstance(i.context_expr, ast.Call))
        return sum(name in ("raises", "warns") for name in names)
    return 0


def test_findings(path, old, new):
    """K1 and K2: a base test absent in the tree, or with fewer assertions."""
    before = tests_of(path, old) if old is not None else {}
    after = tests_of(path, new) if new is not None else {}
    found = []
    for name, (line, count) in before.items():
        if name not in after:
            found.append((line, f"test removed: {name}"))
        elif after[name][1] < count:
            found.append((after[name][0], f"assertions {count} -> {after[name][1]}: {name}"))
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
    return next((found for found in DECISION.findall(text) if kind != REWRITTEN or found != ident), None)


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
    return [(given or [None])[0]
            or next((ident for text in (own if what.partition(": ")[0] in OWN_ONLY else lines)
                     if (ident := decision(text, path, what))), None)
            for path, _line, what, *given in found]


class Unreadable(Exception):
    pass


def git(*args, check=True):
    try:
        done = subprocess.run(["git", *args], capture_output=True)
    except OSError as error:
        raise Unreadable("cannot read: not a git repository") from error
    if check and done.returncode:
        raise Unreadable("cannot read: " + done.stderr.decode(errors="replace").strip())
    return done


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


def decision_lines(top, mb):
    """Return (own, all) lines that can lift. Own: the commit messages since the merge base, the lines
    the branch added to an open change's files, and both files of each change it archived. All: own
    plus both files of every open change."""
    own = git("log", "--reverse", "--format=%B", f"{mb}..HEAD").stdout.decode(errors="replace").splitlines()
    opened = []
    old_archive = set(base_names(mb, ARCHIVE, "-d"))
    for name in ("design.md", "evidence/decisions-log.md"):
        for p in sorted(top.glob(f"openspec/changes/*/{name}")):
            path = p.relative_to(top).as_posix()
            if "archive" in p.relative_to(top).parts:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            shown = git("show", f"{mb}:{path}", check=False)
            opened += text.splitlines()
            own += [line for _n, line in added(shown.stdout.decode(errors="replace"), text)]
        for p in sorted(top.glob(f"{ARCHIVE}/*/{name}")):
            if f"{ARCHIVE}/{p.relative_to(top).parts[3]}" not in old_archive:
                own += p.read_text(encoding="utf-8", errors="replace").splitlines()
    return own, own + opened


def read(base):
    """Return (found, own lines, all lines, suppressions); found is [(path, line, what)] sorted by
    path, then line."""
    if git("rev-parse", "--show-toplevel", check=False).returncode:
        raise Unreadable("cannot read: not a git repository")
    top = Path(git("rev-parse", "--show-toplevel").stdout.decode().strip())
    merge_base = git("merge-base", "HEAD", base, check=False)
    if merge_base.returncode:
        raise Unreadable(f"cannot read: no merge base of HEAD and {base}")
    mb = merge_base.stdout.decode().strip()
    names = git("diff", "--name-only", "--no-renames", "-z", mb).stdout + b"\0" + \
        git("ls-files", "--others", "--exclude-standard", "-z").stdout
    found, count = [], 0
    tiers = top / REGISTRY
    registry = tiers.read_text(encoding="utf-8", errors="replace") if tiers.is_file() else None
    tables = base_tables(mb)
    named, pages = named_files(tables), present_pages(tables)
    archived = {re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p.name) for p in top.glob(f"{ARCHIVE}/*") if p.is_dir()}
    for path in sorted({n.decode() for n in names.split(b"\0") if n}):
        shown = git("show", f"{mb}:{path}", check=False)
        old = None if shown.returncode else decode(shown.stdout)
        try:
            new = decode((top / path).read_bytes()) if (top / path).is_file() else None
        except OSError as error:
            raise Unreadable(f"cannot read: {path}: {error}") from error
        on_path = findings(path, old, new, registry, named) + record_findings(path, old, new, archived, pages)
        found += [(path, *item) for item in on_path]
        count += suppressions(old, new)
    return (found, *decision_lines(top, mb), count)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        found, own, lines, count = read(args[0] if args else DEFAULT_BASE)
    except Unreadable as error:
        print(error, file=sys.stderr)
        return 2
    unlifted = 0
    for (path, line, what, *_), ident in zip(found, lift(found, lines, own)):
        unlifted += ident is None
        print(f"{path}:{line}: {what}: " + (f"lifted by {ident}" if ident else reason(what)))
    if count:
        print(f"suppressions added: {count}")
    return 1 if unlifted else 0


if __name__ == "__main__":
    sys.exit(main())
