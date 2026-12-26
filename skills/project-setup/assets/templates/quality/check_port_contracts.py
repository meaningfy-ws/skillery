#!/usr/bin/env python3
"""Check that each port has a shared contract suite. Standard library only; reads source, imports none.

    python3 scripts/quality/check_port_contracts.py PACKAGE TESTS

A port is a class named `<Thing>ABC` under a folder named `adapters` in PACKAGE that reaches `ABC`
or declares `metaclass=ABCMeta`. Each port needs a class `<Thing>Contract` under TESTS.
Each concrete implementation of a port, in PACKAGE or TESTS (the fake included), needs a class
`Test<Implementation>` under TESTS inheriting that contract, unless the line above its class (or its
first decorator) is a comment naming a decision (DEC-n, D-n or ADR-n).
Classes are matched by name, so two implementations of one port may not share a name.
Each exception a port's abstract method names under a Google-style `Raises:` section (`Name:` or
`Name, Other:` on an indented line) needs a `raises(Name)` or `raises((Name, ...))` call in the contract or a class
it inherits.
Known limits: a `Raises:` line with prose before the colon is not read; a test base imported from
outside TESTS is taken for a class of the same name in it.
Prints `file:line: name: reason` per finding.
Exit codes: 0 clean (nothing printed), 1 a finding, 2 a path cannot be read or parsed (stderr).

The shared suite: a plain class, never collected alone (not `Test...`, not in `test_*.py`); the
fake's test class and each real adapter's inherit it, each in its own lane.

    # tests/unit/<pkg>/adapters/order_repository_contract.py
    class OrderRepositoryContract:
        @pytest.fixture
        def repository(self) -> OrderRepositoryABC:
            raise NotImplementedError

        def test_get_returns_what_was_saved(self, repository): ...

    # tests/unit/...: the fake            # tests/integration/...: the real adapter
    class TestFakeOrderRepository(OrderRepositoryContract): ...
    class TestMongoOrderRepository(OrderRepositoryContract): ...

The port names its exceptions on each abstract method, Google style only; the contract raises each:

    @abstractmethod
    def get(self, order_id):
        \"\"\"Return the order.

        Raises:
            OrderNotFound: when the id is unknown.
        \"\"\"
    # contract: with pytest.raises(OrderNotFound): repository.get("missing")

A real adapter whose backend runs in no lane is exempt by a comment naming a decision on the line
above its class (or its first decorator):

    # no test backend: DEC-4
    class MongoOrderRepository(OrderRepositoryABC): ...
"""

import ast
import re
import sys
from pathlib import Path

DECISION = re.compile(r"\b(DEC|D|ADR)-\d+\b")
RAISES_AND = r"\s*,\s*(?:(?:or|and)\s+)?|\s+(?:or|and)\s+"  # between two names of one entry
RAISES_ENTRY = (
    re.compile(  # a further name has a capital or a dot, so prose such as `or subclass` is none
        rf"([A-Za-z_][\w.]*(?:(?:{RAISES_AND})(?:(?:\w+\.)+\w+|[A-Z]\w*))*)\s*:"
    )
)
ABC_BASES = {"ABC", "ABCMeta"}  # `metaclass=ABCMeta` is recorded among the bases
PORT_SUFFIX = "ABC"
CONTRACT_SUFFIX = "Contract"
ADAPTERS = "adapters"
ABSTRACT_METHOD = "abstractmethod"  # the decorator's name
METACLASS = "metaclass"  # the keyword of a class statement
RAISES_SECTION = "Raises:"  # the heading of a docstring section
RAISES_CALL = "raises"  # as in `pytest.raises`
SECOND_LINE = 2  # the first line number that has a line above it
ARGUMENTS = 2  # PACKAGE and TESTS


class SourceError(Exception):
    """A path cannot be read or parsed; the message is printed on stderr."""


def last_name(node):
    """The last dotted part of a base expression, subscript stripped; None when it has none."""
    if isinstance(node, ast.Subscript):
        return last_name(node.value)
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    return None


def is_abstract(node):
    """DEC-1/D-1: the name ends `ABC` or a method carries `abstractmethod`."""
    return node.name.endswith(PORT_SUFFIX) or any(
        last_name(decorator) == ABSTRACT_METHOD
        for item in node.body
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        for decorator in item.decorator_list
    )


def is_exempt(node, lines):
    """DEC-5: the line above `class`, or above its first decorator, is a comment naming a decision."""
    first = min([node.lineno] + [decorator.lineno for decorator in node.decorator_list])
    above = lines[first - 2].strip() if first >= SECOND_LINE else ""
    return above.startswith("#") and bool(DECISION.search(above))


def documented_raises(docstring):
    """Names under a Google-style `Raises:` section, from the lines at the first entry's indent."""
    names, section, entry_indent = [], None, None
    for line in (docstring or "").splitlines():
        indent = len(line) - len(line.lstrip())
        if section is None:
            section = indent if line.strip() == RAISES_SECTION else None
        elif not line.strip():
            continue
        elif indent <= section:
            break
        else:
            entry_indent = indent if entry_indent is None else entry_indent
            found = RAISES_ENTRY.match(line.strip())
            if indent == entry_indent and found:
                names += [name.split(".")[-1] for name in re.split(RAISES_AND, found.group(1))]
    return names


def port_raises(node):
    """(line, exception name) for each name a port's abstract methods document under `Raises:`."""
    return [
        (item.lineno, name)
        for item in node.body
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        and any(last_name(decorator) == ABSTRACT_METHOD for decorator in item.decorator_list)
        for name in documented_raises(ast.get_docstring(item))
    ]


def proven_raises(node):
    """Names given, alone or in a tuple, as first argument to a call of `raises` inside the class."""
    names = set()
    for call in ast.walk(node):
        if isinstance(call, ast.Call) and last_name(call.func) == RAISES_CALL and call.args:
            first = call.args[0]
            names |= {
                last_name(part)
                for part in (first.elts if isinstance(first, ast.Tuple) else [first])
            }
    return names


def class_entry(node, path, lines):
    bases = [last_name(base) for base in node.bases]
    bases += [last_name(keyword.value) for keyword in node.keywords if keyword.arg == METACLASS]
    return {
        "name": node.name,
        "file": path,
        "line": node.lineno,
        "place": (path.resolve(), node.lineno),  # one, also when TESTS lies inside PACKAGE
        "bases": [base for base in bases if base],
        "abstract": is_abstract(node),
        "exempt": is_exempt(node, lines),
        "documented": port_raises(node),
        "proven": proven_raises(node),
    }


def parse_dir(root):
    """Return the class entries of every *.py under root, in sorted path order."""
    root = Path(root)
    if not root.is_dir():
        raise SourceError(f"cannot read {root}")
    entries = []
    for path in sorted(root.rglob("*.py")):
        try:
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as error:
            raise SourceError(f"{path}:{error.lineno or 1}: cannot parse") from error
        except (OSError, ValueError) as error:
            raise SourceError(f"cannot read {path}: {error}") from error
        lines = text.splitlines()
        entries += [
            class_entry(node, path, lines)
            for node in ast.walk(tree)
            if isinstance(node, ast.ClassDef)
        ]
    return sorted(entries, key=lambda entry: (str(entry["file"]), entry["line"]))


def index_of(entries):
    """Class name to every entry of that name, in the order given."""
    index = {}
    for entry in entries:
        index.setdefault(entry["name"], []).append(entry)
    return index


def chain(entry, index):
    """Every base name `entry` may reach; a repeated name reaches what any of its classes does."""
    seen, pending = set(), list(entry["bases"])
    while pending:
        base = pending.pop()
        if base not in seen:
            seen.add(base)
            pending += [name for same in index.get(base, []) for name in same["bases"]]
    return seen


def heirs(target, index):
    """Places of the classes that surely inherit `target`: of a repeated base name, every class must."""
    found, grown = set(), True
    while grown:
        grown = False
        for entry in (
            entry for same in index.values() for entry in same if entry["place"] not in found
        ):
            for base in entry["bases"]:
                named = {other["place"] for other in index.get(base, [])} - {entry["place"]}
                if base == target or (named and named <= found):
                    found.add(entry["place"])
                    grown = True
                    break
    return found


def ports(package, package_entries, index):
    root = Path(package)
    return [
        entry
        for entry in package_entries
        if entry["name"].endswith(PORT_SUFFIX)
        and len(entry["name"]) > len(PORT_SUFFIX)
        and ADAPTERS in entry["file"].relative_to(root).parts[:-1]
        and ABC_BASES & chain(entry, index)
    ]


def contract_of(port):
    return port["name"][: -len(PORT_SUFFIX)] + CONTRACT_SUFFIX


def implementation_problems(entries, port_list, index, tests_index):
    tested_by = {contract_of(port): heirs(contract_of(port), tests_index) for port in port_list}
    implementations = {}
    for entry in (entry for entry in entries if not entry["abstract"]):
        reached = chain(entry, index)
        for contract in {contract_of(port) for port in port_list if port["name"] in reached}:
            # a test class or a suite is one by the suite it inherits, not by its name alone
            named = entry["name"].startswith("Test") or entry["name"].endswith(CONTRACT_SUFFIX)
            if entry["name"] != contract and not (named and entry["place"] in tested_by[contract]):
                implementations.setdefault((contract, entry["name"]), {})[entry["place"]] = entry
    found = []
    for (contract, name), places in implementations.items():
        test_class = f"Test{name}"
        tested = any(
            test["place"] in tested_by[contract] for test in tests_index.get(test_class, [])
        )
        for entry in places.values():
            others = [
                f"{other['file']}:{other['line']}"
                for other in places.values()
                if other is not entry
            ]
            if entry["exempt"] or (tested and not others):
                continue
            reason = (
                f"name repeated at {', '.join(others)}, "
                f"so {test_class} cannot prove both; rename one"
                if tested
                else f"no {test_class} class inheriting {contract}"
            )
            found.append((str(entry["file"]), entry["line"], f"{name}: {reason}"))
    return found


def problems(package, tests):
    package_entries, tests_entries = parse_dir(package), parse_dir(tests)
    index = index_of(package_entries + tests_entries)
    tests_index = index_of(tests_entries)
    first_index = {
        name: same[:1] for name, same in tests_index.items()
    }  # RISK-2: first by path wins
    found = []
    port_list = ports(package, package_entries, index)
    for port in port_list:
        contract = contract_of(port)
        if contract not in tests_index:
            found.append(
                (
                    str(port["file"]),
                    port["line"],
                    f"{port['name']}: no {contract} class under {tests}",
                )
            )
            continue
        suite = first_index[contract][0]
        proven = suite["proven"].union(
            *(
                first_index[name][0]["proven"]
                for name in chain(suite, first_index)
                if name in first_index
            )
        )
        found += [
            (str(port["file"]), line, f"{name}: no pytest.raises({name}) in {contract}")
            for line, name in port["documented"]
            if name not in proven
        ]
    found += implementation_problems(package_entries + tests_entries, port_list, index, tests_index)
    return [f"{file}:{line}: {text}" for file, line, text in sorted(found)]


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args in (["--help"], ["-h"]):
        print(__doc__)
        return 0
    if len(args) != ARGUMENTS:
        print("usage: check_port_contracts.py PACKAGE TESTS", file=sys.stderr)
        return 2
    try:
        found = problems(*args)
    except SourceError as error:
        print(error, file=sys.stderr)
        return 2
    if found:
        print("\n".join(found))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
