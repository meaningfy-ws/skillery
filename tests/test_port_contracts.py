"""check_port_contracts.py (the template, run as a script) on tmp trees; design D-1 to D-3."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "skills/project-setup/assets/templates/quality/check_port_contracts.py"
)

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
PORT_RAISES = '''\
from abc import ABC, abstractmethod


class OrderRepositoryABC(ABC):
    @abstractmethod
    def get(self, order_id):
        """Return the order.

        Raises:
            OrderNotFound: when the id is unknown,
                even after a retry.
            errors.OrderLocked: when another writer holds it.
        """
'''
PORT_RAISES_LINE = '''\
from abc import ABC, abstractmethod


class OrderRepositoryABC(ABC):
    @abstractmethod
    def get(self, order_id):
        """Return the order.

        Raises:
            OrderNotFound{sep}errors.OrderLocked: when it fails.
        """
'''
PROVING = """\
import pytest


class OrderRepositoryContract:
    def test_get(self, repo):
        with pytest.raises({arg}):
            repo.get("x")
"""
BARE_PROVING = """\
from pytest import raises


class OrderRepositoryContract:
    def test_get(self, repo):
        with raises(OrderNotFound):
            repo.get("x")
        with raises(OrderLocked):
            repo.get("y")
"""
PORT_FILE = "pkg/adapters/order_repository.py"
UNPROVEN = [
    f"{PORT_FILE}:6: {name}: no pytest.raises({name}) in OrderRepositoryContract"
    for name in ("OrderLocked", "OrderNotFound")
]  # sorted: same line, then text
CONTRACT_FILE = "tests/unit/pkg/adapters/order_repository_contract.py"
OTHER = "x = 1\n"
NO_CONTRACT = f"{PORT_FILE}:4: OrderRepositoryABC: no OrderRepositoryContract class under tests"

MONGO = """\
from pkg.adapters.order_repository import OrderRepositoryABC


class MongoOrderRepository(OrderRepositoryABC):
    def get(self, order_id):
        ...
"""
MONGO_FILE = "pkg/adapters/mongo.py"
SECOND_FILE = "pkg/adapters/second.py"
TEST_FILE = "tests/integration/test_mongo.py"
BASE_TREE = {PORT_FILE: PORT, CONTRACT_FILE: CONTRACT, MONGO_FILE: MONGO}
NO_TEST = (
    f"{MONGO_FILE}:4: MongoOrderRepository: no TestMongoOrderRepository class "
    "inheriting OrderRepositoryContract"
)
TEST_CLASS = "class TestMongoOrderRepository(OrderRepositoryContract):\n    pass\n"

# id, files (relative to the tmp root), expected exit code, expected stdout lines
CASES = [
    ("port-without-contract", {PORT_FILE: PORT, "tests/test_x.py": OTHER}, 1, [NO_CONTRACT]),
    ("complete", {PORT_FILE: PORT, CONTRACT_FILE: CONTRACT}, 0, []),
    ("protocol-port", {PORT_FILE: PROTOCOL_PORT, "tests/test_x.py": OTHER}, 0, []),
    ("abcmeta-port", {PORT_FILE: ABCMETA_PORT, "tests/test_x.py": OTHER}, 1, [NO_CONTRACT]),
    ("no-adapters", {"pkg/models.py": PORT, "tests/test_x.py": OTHER}, 0, []),
    (
        "port-outside-package",
        {"pkg/__init__.py": "", "other/adapters/o.py": PORT, "tests/test_x.py": OTHER},
        0,
        [],
    ),
    (
        "contract-class-missing",
        {PORT_FILE: PORT, CONTRACT_FILE: "class Other:\n    pass\n"},
        1,
        [NO_CONTRACT],
    ),
    (
        "indirect-port",
        {
            PORT_FILE: PORT + "\n\nclass CachedRepositoryABC(OrderRepositoryABC):\n    pass\n",
            CONTRACT_FILE: CONTRACT,
        },
        1,
        [f"{PORT_FILE}:10: CachedRepositoryABC: no CachedRepositoryContract class under tests"],
    ),
    (
        "two-ports-sorted",
        {
            "pkg/adapters/b.py": PORT.replace("OrderRepository", "Bee"),
            "pkg/adapters/a.py": PORT.replace("OrderRepository", "Ay"),
            "tests/test_x.py": OTHER,
        },
        1,
        [
            "pkg/adapters/a.py:4: AyABC: no AyContract class under tests",
            "pkg/adapters/b.py:4: BeeABC: no BeeContract class under tests",
        ],
    ),
    ("implementation-tested", {**BASE_TREE, TEST_FILE: TEST_CLASS}, 0, []),
    ("implementation-untested", BASE_TREE, 1, [NO_TEST]),
    (
        "test-class-base-renamed",
        {**BASE_TREE, TEST_FILE: "class TestMongoOrderRepository(OtherContract):\n    pass\n"},
        1,
        [NO_TEST],
    ),
    (
        "exempt-adapter",
        {
            **BASE_TREE,
            MONGO_FILE: MONGO.replace("class Mongo", "# no test backend: DEC-4\nclass Mongo"),
        },
        0,
        [],
    ),
    (
        "exempt-above-decorator",
        {
            **BASE_TREE,
            MONGO_FILE: MONGO.replace("class Mongo", "# no test backend: D-4\n@final\nclass Mongo"),
        },
        0,
        [],
    ),
    (
        "comment-without-decision",
        {**BASE_TREE, MONGO_FILE: MONGO.replace("class Mongo", "# no test backend\nclass Mongo")},
        1,
        [NO_TEST.replace(":4:", ":5:")],
    ),
    (
        "abstract-subclass",
        {
            **BASE_TREE,
            MONGO_FILE: MONGO.replace("    def get", "    @abstractmethod\n    def get").replace(
                "from pkg", "from abc import abstractmethod\nfrom pkg"
            ),
        },
        0,
        [],
    ),
    (
        "abstract-by-name",
        {
            PORT_FILE: PORT,
            CONTRACT_FILE: CONTRACT,
            "pkg/services/base.py": MONGO.replace("MongoOrderRepository", "BaseRepositoryABC"),
        },
        0,
        [],
    ),
    (
        "fake-under-tests",
        {
            PORT_FILE: PORT,
            CONTRACT_FILE: CONTRACT,
            "tests/fakes.py": MONGO.replace("Mongo", "Fake"),
        },
        1,
        [
            "tests/fakes.py:4: FakeOrderRepository: no TestFakeOrderRepository class "
            "inheriting OrderRepositoryContract"
        ],
    ),
    (
        "same-name-as-other-class",  # issue 801: the first by path is no implementation
        {**BASE_TREE, "pkg/adapters/aaa.py": "class MongoOrderRepository:\n    pass\n"},
        1,
        [NO_TEST],
    ),
    (
        "same-name-as-tested-implementation",
        {**BASE_TREE, SECOND_FILE: MONGO, TEST_FILE: TEST_CLASS},
        1,
        [
            f"{one}:4: MongoOrderRepository: name repeated at {other}:4, so TestMongoOrderRepository "
            "cannot prove both; rename one"
            for one, other in ((MONGO_FILE, SECOND_FILE), (SECOND_FILE, MONGO_FILE))
        ],
    ),
    (
        "same-name-base",
        {
            **BASE_TREE,
            "pkg/aaa.py": "class Base:\n    pass\n",
            "pkg/adapters/base.py": "class Base(OrderRepositoryABC):\n    def run(self):\n        ...\n",
            MONGO_FILE: MONGO.replace("(OrderRepositoryABC)", "(Base)"),
        },
        1,
        [
            "pkg/adapters/base.py:1: Base: no TestBase class inheriting OrderRepositoryContract",
            NO_TEST,
        ],
    ),
    ("same-name-port", {**BASE_TREE, "pkg/aaa.py": PROTOCOL_PORT}, 1, [NO_TEST]),
    (
        "same-name-test-base",
        {
            **BASE_TREE,
            TEST_FILE: "class TestMongoOrderRepository(Suite):\n    pass\n",
            "tests/a.py": "class Suite(OrderRepositoryContract):\n    pass\n",
            "tests/b.py": "class Suite:\n    pass\n",
        },
        1,
        [NO_TEST],
    ),
    (
        "same-name-suite-extended",
        {
            **BASE_TREE,
            TEST_FILE: "class TestMongoOrderRepository(Suite):\n    pass\n",
            "tests/a.py": "class Suite(OrderRepositoryContract):\n    pass\n",
            "tests/b.py": "import a\n\n\nclass Suite(a.Suite):\n    pass\n",
        },
        0,
        [],
    ),
    (
        "same-name-as-exempt-adapter",
        {
            **BASE_TREE,
            SECOND_FILE: "# no test backend: DEC-4\n" + MONGO.split("\n\n\n")[1],
            TEST_FILE: TEST_CLASS,
        },
        1,
        [
            f"{MONGO_FILE}:4: MongoOrderRepository: name repeated at {SECOND_FILE}:2, so "
            "TestMongoOrderRepository cannot prove both; rename one"
        ],
    ),
    (
        "same-name-test-class",
        {
            **BASE_TREE,
            TEST_FILE: TEST_CLASS,
            "tests/a.py": "class TestMongoOrderRepository:\n    pass\n",
        },
        0,
        [],
    ),
    (
        "implementation-named-like-a-test",
        {**BASE_TREE, MONGO_FILE: MONGO.replace("MongoOrderRepository", "TestimonialStore")},
        1,
        [
            f"{MONGO_FILE}:4: TestimonialStore: no TestTestimonialStore class "
            "inheriting OrderRepositoryContract"
        ],
    ),
    (
        "fake-named-like-a-test",
        {
            PORT_FILE: PORT,
            CONTRACT_FILE: CONTRACT,
            "tests/fakes.py": MONGO.replace("MongoOrderRepository", "TestimonialStore"),
        },
        1,
        [
            "tests/fakes.py:4: TestimonialStore: no TestTestimonialStore class "
            "inheriting OrderRepositoryContract"
        ],
    ),
    (
        "test-class-is-the-implementation",
        {
            **BASE_TREE,
            TEST_FILE: "class TestMongoOrderRepository(MongoOrderRepository, OrderRepositoryContract):\n"
            "    pass\n",
        },
        0,
        [],
    ),
    ("raises-unproven", {PORT_FILE: PORT_RAISES, CONTRACT_FILE: CONTRACT}, 1, UNPROVEN),
    (
        "raises-partly-proven",
        {PORT_FILE: PORT_RAISES, CONTRACT_FILE: PROVING.format(arg="OrderNotFound")},
        1,
        UNPROVEN[:1],
    ),
    (
        "raises-tuple",
        {
            PORT_FILE: PORT_RAISES,
            CONTRACT_FILE: PROVING.format(arg="(OrderNotFound, errors.OrderLocked)"),
        },
        0,
        [],
    ),
    ("bare-raises-import", {PORT_FILE: PORT_RAISES, CONTRACT_FILE: BARE_PROVING}, 0, []),
    (
        "raises-in-base-contract",
        {
            PORT_FILE: PORT_RAISES,
            CONTRACT_FILE: CONTRACT.replace("Contract:", "Contract(BaseContract):"),
            "tests/base.py": BARE_PROVING.replace("OrderRepositoryContract", "BaseContract"),
        },
        0,
        [],
    ),
    (
        "raises-names-with-comma",
        {PORT_FILE: PORT_RAISES_LINE.format(sep=", "), CONTRACT_FILE: CONTRACT},
        1,
        UNPROVEN,
    ),
    (
        "raises-names-with-or",
        {PORT_FILE: PORT_RAISES_LINE.format(sep=" or "), CONTRACT_FILE: CONTRACT},
        1,
        UNPROVEN,
    ),
    (
        "raises-dotted-lowercase-further-name",
        {
            PORT_FILE: PORT_RAISES_LINE.replace("{sep}errors.OrderLocked", ", struct.error"),
            CONTRACT_FILE: CONTRACT,
        },
        1,
        [line.replace("OrderLocked", "error") for line in UNPROVEN[1:] + UNPROVEN[:1]],
    ),
    (
        "raises-names-on-a-line-proven",
        {PORT_FILE: PORT_RAISES_LINE.format(sep=", "), CONTRACT_FILE: BARE_PROVING},
        0,
        [],
    ),
    (
        "raises-prose-after-a-name",
        {
            PORT_FILE: PORT_RAISES_LINE.replace("{sep}errors.OrderLocked", " or subclass"),
            CONTRACT_FILE: PROVING.format(arg="OrderNotFound"),
        },
        0,
        [],
    ),
    (
        "adapter-named-like-a-contract",
        {**BASE_TREE, MONGO_FILE: MONGO.replace("MongoOrderRepository", "SmartContract")},
        1,
        [
            f"{MONGO_FILE}:4: SmartContract: no TestSmartContract class inheriting OrderRepositoryContract"
        ],
    ),
    (
        "suite-that-implements-its-port",
        {
            PORT_FILE: PORT,
            CONTRACT_FILE: CONTRACT.replace("Contract:", "Contract(OrderRepositoryABC):"),
        },
        0,
        [],
    ),
    ("extra-raises-undocumented", {PORT_FILE: PORT, CONTRACT_FILE: BARE_PROVING}, 0, []),
    ("missing-path", {"tests/test_x.py": OTHER}, 2, []),
    ("unparsable", {PORT_FILE: "class (:\n", "tests/test_x.py": OTHER}, 2, []),
]


def build(root, files):
    for name, source in files.items():
        path = Path(root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")


def run(root, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *(args or ("pkg", "tests"))],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )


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


def test_help_shows_contract_example():
    """DEC-10: --help carries the contract example, the Raises: form and the exemption comment."""
    result = run(Path.cwd(), "--help")
    assert result.returncode == 0
    assert result.stderr == ""
    for part in (
        "class OrderRepositoryContract:",
        "def repository(self)",
        "class TestFakeOrderRepository(OrderRepositoryContract)",
        "class TestMongoOrderRepository(OrderRepositoryContract)",
        "Raises:",
        "# no test backend: DEC-4",
    ):
        assert part in result.stdout, part


DRIFT_PORT = '''\
from abc import ABC, abstractmethod


class OrderRepositoryABC(ABC):
    @abstractmethod
    def add(self, order):
        ...

    @abstractmethod
    def list(self):
        """List the orders in insertion order."""
'''
DRIFT_FAKE = """\
from pkg.adapters.order_repository import OrderRepositoryABC


class FakeOrderRepository(OrderRepositoryABC):
    def __init__(self):
        self.orders = []

    def add(self, order):
        self.orders.append(order)

    def list(self):
        return list(reversed(self.orders))
"""
DRIFT_CONTRACT = """\
import pytest


class OrderRepositoryContract:
    @pytest.fixture
    def repository(self):
        raise NotImplementedError

    def test_list_in_insertion_order(self, repository):
        repository.add("a")
        repository.add("b")
        assert repository.list() == ["a", "b"]
"""
DRIFT_FAKE_TEST = """\
import pytest

from pkg.adapters.fake_order_repository import FakeOrderRepository
from tests.unit.pkg.adapters.order_repository_contract import OrderRepositoryContract


class TestFakeOrderRepository(OrderRepositoryContract):
    @pytest.fixture
    def repository(self):
        return FakeOrderRepository()
"""
DRIFT_REAL_TEST = """\
import pytest

from tests.unit.pkg.adapters.order_repository_contract import OrderRepositoryContract


class StandInStore:
    def __init__(self):
        self.orders = []

    def add(self, order):
        self.orders.append(order)

    def list(self):
        return list(self.orders)


class TestStandInOrderRepository(OrderRepositoryContract):
    @pytest.fixture
    def repository(self):
        return StandInStore()
"""


def test_drifted_fake_fails_shared_suite(tmp_path):
    """The fake listing in reverse fails its test class; the real adapter's passes; only the two run."""
    package_files = {
        name: ""
        for name in (
            "pkg/__init__.py",
            "pkg/adapters/__init__.py",
            "tests/__init__.py",
            "tests/unit/__init__.py",
            "tests/unit/pkg/__init__.py",
            "tests/unit/pkg/adapters/__init__.py",
            "tests/integration/__init__.py",
        )
    }
    build(
        tmp_path,
        {
            **package_files,
            "pytest.ini": "[pytest]\npythonpath = .\n",
            "pkg/adapters/order_repository.py": DRIFT_PORT,
            "pkg/adapters/fake_order_repository.py": DRIFT_FAKE,
            "tests/unit/pkg/adapters/order_repository_contract.py": DRIFT_CONTRACT,
            "tests/unit/test_fake.py": DRIFT_FAKE_TEST,
            "tests/integration/test_real.py": DRIFT_REAL_TEST,
        },
    )
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    verdicts = {
        line.split()[1]: line.split()[0]
        for line in result.stdout.splitlines()
        if line.startswith(("PASSED ", "FAILED "))
    }
    test = "test_list_in_insertion_order"
    assert verdicts == {
        f"tests/unit/test_fake.py::TestFakeOrderRepository::{test}": "FAILED",
        f"tests/integration/test_real.py::TestStandInOrderRepository::{test}": "PASSED",
    }, result.stdout
    assert result.returncode == 1


def clean_tree(tmp_path):
    build(tmp_path, {**BASE_TREE, TEST_FILE: TEST_CLASS})
    assert run(tmp_path).returncode == 0


def test_new_implementation_untested(tmp_path):
    """INV-2 create: an adapter added to a clean tree fails the check."""
    clean_tree(tmp_path)
    build(tmp_path, {"pkg/adapters/second.py": MONGO.replace("Mongo", "Second")})
    result = run(tmp_path)
    assert (result.returncode, "SecondOrderRepository" in result.stdout) == (1, True)


def test_test_class_base_renamed(tmp_path):
    """INV-2 update: renaming the test class base breaks a clean tree."""
    clean_tree(tmp_path)
    build(tmp_path, {TEST_FILE: TEST_CLASS.replace("OrderRepositoryContract", "Renamed")})
    assert run(tmp_path).returncode == 1


def test_test_class_removed(tmp_path):
    """INV-2 delete: removing the test class breaks a clean tree."""
    clean_tree(tmp_path)
    (tmp_path / TEST_FILE).unlink()
    build(tmp_path, {"tests/test_x.py": OTHER})
    assert run(tmp_path).returncode == 1


def test_tests_folder_inside_package(tmp_path):
    """A class read twice, once per path, does not repeat its own name."""
    build(
        tmp_path,
        {
            PORT_FILE: PORT,
            "pkg/tests/contract.py": CONTRACT,
            "pkg/tests/fakes.py": MONGO,
            "pkg/tests/test_mongo.py": TEST_CLASS,
        },
    )
    result = run(tmp_path, "pkg", "pkg/tests")
    assert (result.returncode, result.stdout) == (0, "")


def test_quiet_iff_clean(tmp_path):
    """INV-1: exit 0 if and only if stdout is empty, over every case; exit 2 prints to stderr only."""
    for index, (name, files, _code, _lines) in enumerate(CASES):
        root = tmp_path / str(index)
        build(root, files)
        result = run(root)
        if result.returncode == 2:
            assert result.stdout == "", name
            assert result.stderr, name
        else:
            assert (result.returncode == 0) == (result.stdout == ""), name
