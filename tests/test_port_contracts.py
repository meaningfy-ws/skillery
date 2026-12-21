"""check_port_contracts.py (the template, run as a script) on tmp trees; design D-1 to D-3."""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (Path(__file__).resolve().parent.parent
          / "skills/project-setup/assets/templates/quality/check_port_contracts.py")

PORT = """\
from abc import ABC, abstractmethod


class OrderRepositoryABC(ABC):
    @abstractmethod
    def get(self, order_id):
        ...
"""
CONTRACT = """\
class OrderRepositoryContract:
    def test_get(self, repo):
        ...
"""
ABCMETA_PORT = """\
from abc import ABCMeta


class OrderRepositoryABC(metaclass=ABCMeta):
    pass
"""
PROTOCOL_PORT = """\
from typing import Protocol


class OrderRepositoryABC(Protocol):
    def get(self, order_id):
        ...
"""
PORT_FILE = "pkg/adapters/order_repository.py"
CONTRACT_FILE = "tests/unit/pkg/adapters/order_repository_contract.py"
OTHER = "x = 1\n"
NO_CONTRACT = (f"{PORT_FILE}:4: OrderRepositoryABC: "
               "no OrderRepositoryContract class under tests")

# id, files (relative to the tmp root), expected exit code, expected stdout lines
CASES = [
    ("port-without-contract", {PORT_FILE: PORT, "tests/test_x.py": OTHER}, 1, [NO_CONTRACT]),
    ("complete", {PORT_FILE: PORT, CONTRACT_FILE: CONTRACT}, 0, []),
    ("protocol-port", {PORT_FILE: PROTOCOL_PORT, "tests/test_x.py": OTHER}, 0, []),
    ("abcmeta-port", {PORT_FILE: ABCMETA_PORT, "tests/test_x.py": OTHER}, 1, [NO_CONTRACT]),
    ("no-adapters", {"pkg/models.py": PORT, "tests/test_x.py": OTHER}, 0, []),
    ("port-outside-package", {"pkg/__init__.py": "", "other/adapters/o.py": PORT,
                              "tests/test_x.py": OTHER}, 0, []),
    ("contract-class-missing", {PORT_FILE: PORT, CONTRACT_FILE: "class Other:\n    pass\n"}, 1,
     [NO_CONTRACT]),
    ("indirect-port", {PORT_FILE: PORT + "\n\nclass CachedRepositoryABC(OrderRepositoryABC):\n    pass\n",
                       CONTRACT_FILE: CONTRACT}, 1,
     [f"{PORT_FILE}:10: CachedRepositoryABC: no CachedRepositoryContract class under tests"]),
    ("two-ports-sorted", {"pkg/adapters/b.py": PORT.replace("OrderRepository", "Bee"),
                          "pkg/adapters/a.py": PORT.replace("OrderRepository", "Ay"),
                          "tests/test_x.py": OTHER}, 1,
     ["pkg/adapters/a.py:4: AyABC: no AyContract class under tests",
      "pkg/adapters/b.py:4: BeeABC: no BeeContract class under tests"]),
    ("missing-path", {"tests/test_x.py": OTHER}, 2, []),
    ("unparsable", {PORT_FILE: "class (:\n", "tests/test_x.py": OTHER}, 2, []),
]


def build(root, files):
    for name, source in files.items():
        path = Path(root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")


def run(root, *args):
    return subprocess.run([sys.executable, str(SCRIPT), *(args or ("pkg", "tests"))], cwd=root,
                          capture_output=True, text=True, check=False)


@pytest.mark.parametrize("files,code,lines", [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_cases(tmp_path, files, code, lines):
    build(tmp_path, files)
    result = run(tmp_path)
    assert (result.returncode, result.stdout.splitlines()) == (code, lines), result.stderr


def test_missing_path_message(tmp_path):
    build(tmp_path, {"tests/test_x.py": OTHER})
    assert run(tmp_path).stderr.startswith("cannot read pkg")


def test_unparsable_message(tmp_path):
    build(tmp_path, {PORT_FILE: "class (:\n", "tests/test_x.py": OTHER})
    assert run(tmp_path).stderr.startswith(f"{PORT_FILE}:1: cannot parse")


def test_quiet_iff_clean(tmp_path):
    """INV-1: exit 0 if and only if stdout is empty, over every case; exit 2 prints to stderr only."""
    for index, (name, files, _code, _lines) in enumerate(CASES):
        root = tmp_path / str(index)
        build(root, files)
        result = run(root)
        if result.returncode == 2:
            assert result.stdout == "" and result.stderr, name
        else:
            assert (result.returncode == 0) == (result.stdout == ""), name
