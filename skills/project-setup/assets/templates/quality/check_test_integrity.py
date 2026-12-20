#!/usr/bin/env python3
"""Check that no test, scenario, contract or gate was weakened without a decision. Stdlib only.

    python3 scripts/quality/check_test_integrity.py [BASE]

Compares the working tree (untracked files included) with the merge base of HEAD and BASE
(default develop). Prints `file:line: what: reason` per finding; a finding is lifted when a commit
message since the merge base or an open change's design.md or evidence/decisions-log.md holds a
line with a decision id (DEC-n, D-n or ADR-n) and the finding's path.
Exit codes: 0 clean or all lifted, 1 an unlifted finding, 2 the repository cannot be read.
"""
import ast
import fnmatch
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

DEFAULT_BASE = "develop"
DECISION = re.compile(r"\b(?:DEC|D|ADR)-\d+\b")
K4_GLOBS = ("*.feature", "openspec/specs/*", "openspec/changes/*/specs/*")
K6_NAMES = ("mypy.ini", "ruff.toml", ".coveragerc", ".importlinter", "pytest.ini", ".semgrepignore", "conftest.py")
K6_PREFIX = "scripts/quality/"


def findings(path, old, new):
    """Return [(line, what)] for one path; old and new are its text, or None when absent."""
    if old == new:
        return []
    if any(fnmatch.fnmatchcase(path, glob) for glob in K4_GLOBS):
        what = "scenario or spec changed"
    elif PurePosixPath(path).name in K6_NAMES or path.startswith(K6_PREFIX):
        what = "gate config changed"
    elif path.startswith("tests/") and fnmatch.fnmatchcase(PurePosixPath(path).name, "test_*.py") \
            or fnmatch.fnmatchcase(path, "tests/*_test.py"):
        return test_findings(path, old, new)
    else:
        return []
    before, after = (old or "").splitlines(), (new or "").splitlines()
    line = next((i for i, (a, b) in enumerate(zip(before, after), 1) if a != b), min(len(before), len(after)) + 1)
    return [(line if new is not None else 1, what)]


def tests_of(path, text):
    """Return {qualname: (line, assertion count)} of the test functions of one parsed file."""
    try:
        tree = ast.parse(text)
    except SyntaxError as error:
        raise Unreadable(f"{path}:{error.lineno or 1}: cannot parse") from error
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
    """K1 and K2: a base test absent in the tree, or with fewer assertions. Non-UTF-8 files are skipped."""
    try:
        (old or "").encode(), (new or "").encode()
    except UnicodeEncodeError:
        return []
    before = tests_of(path, old) if old is not None else {}
    after = tests_of(path, new) if new is not None else {}
    found = []
    for name, (line, count) in before.items():
        if name not in after:
            found.append((line, f"test removed: {name}"))
        elif after[name][1] < count:
            found.append((after[name][0], f"assertions {count} -> {after[name][1]}: {name}"))
    return sorted(found)


def lift(found, lines):
    """Per finding (path, line, what): the first decision id on a line that also holds its path."""
    return [next((m.group() for text in lines if path in text and (m := DECISION.search(text))), None)
            for path, _line, _what in found]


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


def read(base):
    """Return (found, decision lines); found is [(path, line, what)] sorted by path, then line."""
    if git("rev-parse", "--show-toplevel", check=False).returncode:
        raise Unreadable("cannot read: not a git repository")
    top = Path(git("rev-parse", "--show-toplevel").stdout.decode().strip())
    merge_base = git("merge-base", "HEAD", base, check=False)
    if merge_base.returncode:
        raise Unreadable(f"cannot read: no merge base of HEAD and {base}")
    mb = merge_base.stdout.decode().strip()
    names = git("diff", "--name-only", "--no-renames", "-z", mb).stdout + b"\0" + \
        git("ls-files", "--others", "--exclude-standard", "-z").stdout
    found = []
    for path in sorted({n.decode() for n in names.split(b"\0") if n}):
        shown = git("show", f"{mb}:{path}", check=False)
        old = None if shown.returncode else shown.stdout.decode("utf-8", "surrogateescape")
        try:
            new = (top / path).read_bytes().decode("utf-8", "surrogateescape") if (top / path).is_file() else None
        except OSError as error:
            raise Unreadable(f"cannot read: {path}: {error}") from error
        found += [(path, line, what) for line, what in findings(path, old, new)]
    lines = git("log", "--reverse", "--format=%B", f"{mb}..HEAD").stdout.decode(errors="replace").splitlines()
    for name in ("design.md", "evidence/decisions-log.md"):
        for p in sorted(top.glob(f"openspec/changes/*/{name}")):
            if "archive" not in p.relative_to(top).parts:
                lines += p.read_text(encoding="utf-8", errors="replace").splitlines()
    return found, lines


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        found, lines = read(args[0] if args else DEFAULT_BASE)
    except Unreadable as error:
        print(error, file=sys.stderr)
        return 2
    unlifted = 0
    for (path, line, what), ident in zip(found, lift(found, lines)):
        unlifted += ident is None
        print(f"{path}:{line}: {what}: " + (f"lifted by {ident}" if ident else "no decision line names this path"))
    return 1 if unlifted else 0


if __name__ == "__main__":
    sys.exit(main())
