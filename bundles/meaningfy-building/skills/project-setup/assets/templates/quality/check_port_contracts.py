#!/usr/bin/env python3
"""Check that each port has a shared contract suite. Standard library only; reads source, imports none.

    python3 scripts/quality/check_port_contracts.py PACKAGE TESTS

A port is a class named `<Thing>ABC` under a folder named `adapters` in PACKAGE that reaches `ABC`
or declares `metaclass=ABCMeta`. Each port needs a class `<Thing>Contract` under TESTS.
Each concrete implementation of a port, in PACKAGE or TESTS (the fake included), needs a class
`Test<Implementation>` under TESTS inheriting that contract, unless the line above its class (or its
first decorator) is a comment naming a decision (DEC-n, D-n or ADR-n).
Each exception a port's abstract method names under a Google-style `Raises:` section (one `Name:`
per indented line) needs a `raises(Name)` or `raises((Name, ...))` call in the contract or a class
it inherits.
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
RAISES_ENTRY = re.compile(r"([A-Za-z_][\w.]*)\s*:")
ABC_BASES = {"ABC", "ABCMeta"}  # `metaclass=ABCMeta` is recorded among the bases
PORT_SUFFIX = "ABC"
CONTRACT_SUFFIX = "Contract"
ADAPTERS = "adapters"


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
        last_name(decorator) == "abstractmethod"
        for item in node.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        for decorator in item.decorator_list)


def is_exempt(node, lines):
    """DEC-5: the line above `class`, or above its first decorator, is a comment naming a decision."""
    first = min([node.lineno] + [decorator.lineno for decorator in node.decorator_list])
    above = lines[first - 2].strip() if first >= 2 else ""
    return above.startswith("#") and bool(DECISION.search(above))


def documented_raises(docstring):
    """Names under a Google-style `Raises:` section: one `Name:` per line at the first entry's indent."""
    names, section, entry_indent = [], None, None
    for line in (docstring or "").splitlines():
        indent = len(line) - len(line.lstrip())
        if section is None:
            section = indent if line.strip() == "Raises:" else None
        elif not line.strip():
            continue
        elif indent <= section:
            break
        else:
            entry_indent = indent if entry_indent is None else entry_indent
            found = RAISES_ENTRY.match(line.strip())
            if indent == entry_indent and found:
                names.append(found.group(1).split(".")[-1])
    return names


def port_raises(node):
    """(line, exception name) for each name a port's abstract methods document under `Raises:`."""
    return [(item.lineno, name) for item in node.body
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            and any(last_name(decorator) == "abstractmethod" for decorator in item.decorator_list)
            for name in documented_raises(ast.get_docstring(item))]


def proven_raises(node):
    """Names given, alone or in a tuple, as first argument to a call of `raises` inside the class."""
    names = set()
    for call in ast.walk(node):
        if isinstance(call, ast.Call) and last_name(call.func) == "raises" and call.args:
            first = call.args[0]
            names |= {last_name(part) for part in (first.elts if isinstance(first, ast.Tuple) else [first])}
    return names


def class_entry(node, path, lines):
    bases = [last_name(base) for base in node.bases]
    bases += [last_name(keyword.value) for keyword in node.keywords if keyword.arg == "metaclass"]
    return {"name": node.name, "file": path, "line": node.lineno,
            "bases": [base for base in bases if base],
            "abstract": is_abstract(node), "exempt": is_exempt(node, lines),
            "documented": port_raises(node), "proven": proven_raises(node)}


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
        entries += [class_entry(node, path, lines)
                    for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    return sorted(entries, key=lambda entry: (str(entry["file"]), entry["line"]))


def index_of(entries):
    """Class name to its entry; the first by sorted path wins (RISK-2)."""
    index = {}
    for entry in entries:
        index.setdefault(entry["name"], entry)
    return index


def chain(name, index):
    """Every base name reached from `name`, transitively, by name."""
    seen, pending = set(), list(index[name]["bases"]) if name in index else []
    while pending:
        base = pending.pop()
        if base not in seen:
            seen.add(base)
            pending += index[base]["bases"] if base in index else []
    return seen


def ports(package, package_entries, index):
    root = Path(package)
    return [entry for entry in package_entries
            if entry["name"].endswith(PORT_SUFFIX) and len(entry["name"]) > len(PORT_SUFFIX)
            and ADAPTERS in entry["file"].relative_to(root).parts[:-1]
            and ABC_BASES & chain(entry["name"], index)]


def contract_of(port):
    return port["name"][:-len(PORT_SUFFIX)] + CONTRACT_SUFFIX


def is_implementation(entry):
    name = entry["name"]
    return not (entry["abstract"] or entry["exempt"]
                or name.startswith("Test") or name.endswith(CONTRACT_SUFFIX))


def problems(package, tests):
    package_entries, tests_entries = parse_dir(package), parse_dir(tests)
    index = index_of(package_entries + tests_entries)
    tests_index = index_of(tests_entries)
    found = []
    port_list = ports(package, package_entries, index)
    for port in port_list:
        contract = contract_of(port)
        if contract not in tests_index:
            found.append((str(port["file"]), port["line"],
                          f"{port['name']}: no {contract} class under {tests}"))
            continue
        proven = set().union(*(tests_index[name]["proven"]
                               for name in {contract} | chain(contract, tests_index)
                               if name in tests_index))
        found += [(str(port["file"]), line, f"{name}: no pytest.raises({name}) in {contract}")
                  for line, name in port["documented"] if name not in proven]
    for entry in package_entries + tests_entries:
        if not is_implementation(entry):
            continue
        reached = chain(entry["name"], index)
        for port in port_list:
            if port["name"] not in reached:
                continue
            contract, test_class = contract_of(port), f"Test{entry['name']}"
            if contract not in chain(test_class, tests_index):
                found.append((str(entry["file"]), entry["line"],
                              f"{entry['name']}: no {test_class} class inheriting {contract}"))
    return [f"{file}:{line}: {text}" for file, line, text in sorted(found)]


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args in (["--help"], ["-h"]):
        print(__doc__)
        return 0
    if len(args) != 2:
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
