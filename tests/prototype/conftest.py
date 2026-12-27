"""A built prototype for the gate tests: the skill's template, with the fixture laid on top.

``static_gates.py`` and ``browser_gate.py`` need Node, so their names keep them out of plain pytest
(``make prototype-static``, ``make prototype-e2e``).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
TEMPLATE = REPO / "skills/product-discovery/assets/template"
FIXTURE = REPO / "tests/fixtures/prototype"
STATIC = REPO / "skills/product-discovery/assets/static"
UNTRACKED = shutil.ignore_patterns(
    "node_modules",
    "dist",
    "generated",
    "test-results",
    "playwright-report",
    "__pycache__",
    "data.js",
)


class Prototype:
    """One scratch copy of a prototype, free to break."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def run(self, *command: str) -> subprocess.CompletedProcess[str]:
        # The model step's `python3` and `linkml-validate` are the ones running these tests.
        path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"
        return subprocess.run(
            command,
            cwd=self.root,
            env={**os.environ, "PATH": path},
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )

    def passes(self, *command: str) -> None:
        result = self.run(*command)
        assert result.returncode == 0, result.stdout

    def fails(self, script: str, *fragments: str) -> None:
        """`npm run <script>` fails and its output holds each fragment."""
        result = self.run("npm", "run", script)
        assert result.returncode != 0, result.stdout
        for fragment in fragments:
            assert fragment in result.stdout, result.stdout

    def read(self, name: str) -> str:
        return (self.root / name).read_text(encoding="utf-8")

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def replace(self, name: str, old: str, new: str) -> None:
        text = self.read(name)
        assert old in text, f"{name} no longer holds {old!r}"
        self.write(name, text.replace(old, new, 1))

    def append(self, name: str, text: str) -> None:
        self.write(name, self.read(name) + text)


@pytest.fixture(scope="session")
def installed(tmp_path_factory) -> Path:
    """The one ``npm ci`` of the session."""
    root = tmp_path_factory.mktemp("installed") / "template"
    shutil.copytree(TEMPLATE, root, ignore=UNTRACKED)
    Prototype(root).passes("npm", "ci", "--no-audit", "--no-fund")
    return root


def clone(installed: Path, root: Path, *overlays: Path) -> Prototype:
    shutil.copytree(installed, root, ignore=UNTRACKED)
    # Hard links: each copy gets its own tree without a second install.
    shutil.copytree(
        installed / "node_modules", root / "node_modules", symlinks=True, copy_function=os.link
    )
    for overlay in overlays:
        shutil.copytree(overlay, root, dirs_exist_ok=True)
    return Prototype(root)


@pytest.fixture
def template(installed: Path, tmp_path: Path) -> Prototype:
    return clone(installed, tmp_path / "template")


@pytest.fixture
def prototype(installed: Path, tmp_path: Path) -> Prototype:
    return clone(installed, tmp_path / "prototype", FIXTURE)


@pytest.fixture(scope="session")
def static_installed(tmp_path_factory) -> Path:
    """The static template's one ``npm ci`` of the session."""
    root = tmp_path_factory.mktemp("installed") / "static"
    shutil.copytree(STATIC, root, ignore=UNTRACKED)
    Prototype(root).passes("npm", "ci", "--no-audit", "--no-fund")
    return root


@pytest.fixture
def static_template(static_installed: Path, tmp_path: Path) -> Prototype:
    """A static mock as the skill starts it: the static template and the one model step."""
    mock = clone(static_installed, tmp_path / "static")
    mock.write(
        "scripts/prepare_model.py",
        (TEMPLATE / "scripts/prepare_model.py").read_text(encoding="utf-8"),
    )
    return mock
