"""Tests of the prototype template's model step (``scripts/prepare_model.py``).

Each test builds a small project in a temporary folder and runs the script as the template's
``package.json`` does: ``prepare_model.py prototype.json src/generated``.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (Path(__file__).resolve().parents[1]
          / "skills/product-discovery/assets/template/scripts/prepare_model.py")

SCHEMA = """\
id: https://example.org/proto
name: proto
prefixes: {linkml: "https://w3id.org/linkml/", ex: "https://example.org/"}
default_prefix: ex
imports: [linkml:types]
default_range: string
classes:
  Request:
    attributes:
      id: {identifier: true}
      cost: {range: decimal}
      raised_on: {range: date}
"""

INSTANCES = """\
- id: R-1
  cost: 12.50
  raised_on: 2026-12-01
- id: R-2
"""

REQUESTS = "model/instances/requests.yaml"

# The spike's tested file for a folder `src/domains/requests/`.
DOMAINS_TS = """\
import { live as requestsLive } from '../domains/requests/live'
import { mock as requestsMock } from '../domains/requests/mock'
import type { Port as requestsPort } from '../domains/requests/port'

const mode = import.meta.env.MODE === 'live' ? 'live' : 'mock'
const requestsBoth: Record<'mock' | 'live', requestsPort> = { mock: requestsMock, live: requestsLive }
export const requests = requestsBoth[mode]
"""


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def settings(root: Path, *files: str, schema: str = "model/schema.yaml") -> None:
    instances = [{"class": "Request", "file": file} for file in files]
    write(root, "prototype.json", json.dumps({"schema": schema, "instances": instances}))


@pytest.fixture
def project(tmp_path: Path) -> Path:
    write(tmp_path, "model/schema.yaml", SCHEMA)
    write(tmp_path, REQUESTS, INSTANCES)
    settings(tmp_path, REQUESTS)
    return tmp_path


def prepare(root: Path, **env: str) -> subprocess.CompletedProcess[str]:
    bin_dir = str(Path(sys.executable).parent)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", **env}
    return subprocess.run(
        [sys.executable, str(SCRIPT), "prototype.json", "src/generated"],
        cwd=root, env=env, capture_output=True, text=True, check=False,
    )


def prepared(root: Path) -> Path:
    result = prepare(root)
    assert result.returncode == 0, result.stdout + result.stderr
    return root / "src/generated"


def assert_stopped(root: Path, code: int, *fragments: str) -> None:
    result = prepare(root)
    assert result.returncode == code, result.stdout + result.stderr
    for fragment in fragments:
        assert fragment in result.stderr
    assert "Traceback" not in result.stderr
    assert not (root / "src/generated").exists()


def test_dates_and_decimals_are_typed(project: Path) -> None:
    out = prepared(project)

    types = (out / "types.ts").read_text(encoding="utf-8")
    assert "raised_on?: string" in types
    assert "cost?: number" in types
    rows = json.loads((out / "requests.json").read_text(encoding="utf-8"))
    assert rows[0] == {"id": "R-1", "cost": 12.5, "raised_on": "2026-12-01"}


def test_blank_optional_value_is_left_out(project: Path) -> None:
    nested = "      lines: {range: Line, multivalued: true, inlined_as_list: true}\n"
    line = "  Line:\n    attributes:\n      note: {}\n      count: {required: true}\n"
    write(project, "model/schema.yaml", SCHEMA + nested + line)
    write(project, REQUESTS, "- id: R-1\n  cost:\n  lines:\n    - count: one\n      note: ~\n")

    out = prepared(project)

    rows = json.loads((out / "requests.json").read_text(encoding="utf-8"))
    assert rows == [{"id": "R-1", "lines": [{"count": "one"}]}]


def test_blank_required_value_fails(project: Path) -> None:
    write(project, "model/schema.yaml", SCHEMA + "      owner: {required: true}\n")
    write(project, REQUESTS, "- id: R-1\n  owner:\n")

    assert_stopped(project, 1, f"{REQUESTS}: ", "owner")


def test_bad_instance_fails(project: Path) -> None:
    write(project, REQUESTS, "- cost: 1\n")

    assert_stopped(project, 1, f"{REQUESTS}: ", "'id' is a required property")


def test_one_bad_of_many_fails(project: Path) -> None:
    write(project, "model/instances/good.yaml", "- id: G-1\n")
    write(project, REQUESTS, "- id: R-1\n- id: R-2\n  cost: much\n")
    settings(project, "model/instances/good.yaml", REQUESTS)

    assert_stopped(project, 1, f"{REQUESTS}: ", "much")


def test_missing_instance_fails(project: Path) -> None:
    (project / REQUESTS).unlink()

    assert_stopped(project, 2, f"prepare-model: cannot read {REQUESTS}")


def test_edited_output_is_rewritten(project: Path) -> None:
    out = prepared(project)
    written = (out / "requests.json").read_text(encoding="utf-8")
    write(out, "requests.json", "[]")
    write(out, "hand.json", "[]")
    write(out, "own/hand.json", "[]")

    prepared(project)

    assert (out / "requests.json").read_text(encoding="utf-8") == written
    assert sorted(p.name for p in out.iterdir()) == ["domains.ts", "requests.json", "types.ts"]


def test_schema_change_revalidates(project: Path) -> None:
    prepared(project)
    write(project, "model/schema.yaml", SCHEMA + "      owner: {required: true}\n")

    assert_stopped(project, 1, f"{REQUESTS}: ", "'owner' is a required property")


def test_failure_removes_old_output(project: Path) -> None:
    prepared(project)
    write(project, "prototype.json", "{")

    assert_stopped(project, 2, "prepare-model: cannot read prototype.json")


@pytest.mark.parametrize(
    ("name", "text"),
    [("model/schema.yaml", "classes: ["), (REQUESTS, "- id: [")],
)
def test_unparsable_file_fails(project: Path, name: str, text: str) -> None:
    write(project, name, text)

    assert_stopped(project, 2, f"prepare-model: cannot read {name}")


def test_duplicate_stem_fails(project: Path) -> None:
    write(project, "other/requests.yaml", "- id: R-9\n")
    settings(project, REQUESTS, "other/requests.yaml")

    assert_stopped(project, 2, "prepare-model: requests: duplicate")


@pytest.mark.parametrize("missing", ["library", "command"])
def test_missing_linkml_fails(project: Path, tmp_path: Path, missing: str) -> None:
    empty = tmp_path / "empty"
    write(empty, "linkml/__init__.py", "raise ImportError('no linkml')\n")
    env = {"PYTHONPATH": str(empty)} if missing == "library" else {"PATH": str(empty)}
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "prototype.json", "src/generated"],
        cwd=project, env={**os.environ, **env}, capture_output=True, text=True, check=False,
    )

    assert result.returncode == 2, result.stderr
    assert result.stderr == "prepare-model: LinkML missing; run through uv run\n"
    assert not (project / "src/generated").exists()


def test_domains_wired(project: Path) -> None:
    write(project, "src/domains/requests/port.ts", "export interface Port {}\n")

    out = prepared(project)

    assert (out / "domains.ts").read_text(encoding="utf-8") == DOMAINS_TS


def test_no_domain_writes_empty_module(project: Path) -> None:
    settings(project, schema="")

    out = prepared(project)

    assert [p.name for p in out.iterdir()] == ["domains.ts"]
    assert (out / "domains.ts").read_text(encoding="utf-8") == "export {}\n"


def test_bad_domain_name_fails(project: Path) -> None:
    write(project, "src/domains/my-requests/port.ts", "export interface Port {}\n")

    assert_stopped(project, 2, "prepare-model: my-requests: not a domain name")


# The static mode: `prepare_model.py --static prototype.json data.js`.

ROWS = [{"id": "R-1", "cost": 12.5, "raised_on": "2026-12-01"}, {"id": "R-2"}]


def prepare_static(root: Path, target: str = "data.js") -> subprocess.CompletedProcess[str]:
    bin_dir = str(Path(sys.executable).parent)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--static", "prototype.json", target],
        cwd=root, env=env, capture_output=True, text=True, check=False,
    )


def static_data(root: Path) -> object:
    result = prepare_static(root)
    assert result.returncode == 0, result.stdout + result.stderr
    text = (root / "data.js").read_text(encoding="utf-8")
    assert text.startswith("window.DATA = ")
    assert text.endswith(";\n")
    return json.loads(text.removeprefix("window.DATA = ").removesuffix(";\n"))


def assert_static_stopped(root: Path, code: int, *fragments: str) -> None:
    result = prepare_static(root)
    assert result.returncode == code, result.stdout + result.stderr
    for fragment in fragments:
        assert fragment in result.stderr
    assert "Traceback" not in result.stderr
    assert not (root / "data.js").exists()


def tree(root: Path) -> dict[str, bytes | None]:
    """Every path under ``root`` but the root's ``data.js``, a file with its bytes."""
    return {
        str(path.relative_to(root)): path.read_bytes() if path.is_file() else None
        for path in root.rglob("*") if path != root / "data.js"
    }


def test_static_writes_instances(project: Path) -> None:
    assert static_data(project) == {"requests": ROWS}

    settings(project, schema="")
    assert static_data(project) == {}


def test_static_rewrites_edited_output(project: Path) -> None:
    static_data(project)
    write(project, "data.js", "window.DATA = {};\n")

    assert static_data(project) == {"requests": ROWS}


def test_static_schema_change_fails(project: Path) -> None:
    static_data(project)
    write(project, "model/schema.yaml", SCHEMA + "      owner: {required: true}\n")

    assert_static_stopped(project, 1, f"{REQUESTS}: ", "'owner' is a required property")


def test_static_missing_instance_fails(project: Path) -> None:
    static_data(project)
    (project / REQUESTS).unlink()

    assert_static_stopped(project, 2, f"prepare-model: cannot read {REQUESTS}")


def test_static_one_bad_of_many_fails(project: Path) -> None:
    write(project, "model/instances/good.yaml", "- id: G-1\n")
    write(project, REQUESTS, "- id: R-1\n- id: R-2\n  cost: much\n")
    settings(project, "model/instances/good.yaml", REQUESTS)

    assert_static_stopped(project, 1, f"{REQUESTS}: ", "much")


def test_static_failure_removes_data(project: Path) -> None:
    static_data(project)
    write(project, "prototype.json", "{")
    before = tree(project)

    assert_static_stopped(project, 2, "prepare-model: cannot read prototype.json")
    assert tree(project) == before


def test_static_duplicate_stem_fails(project: Path) -> None:
    static_data(project)
    write(project, "other/requests.yaml", "- id: R-9\n")
    settings(project, REQUESTS, "other/requests.yaml")

    assert_static_stopped(project, 2, "prepare-model: requests: duplicate")


def test_static_leaves_neighbours(project: Path) -> None:
    write(project, "index.html", "<main></main>\n")
    write(project, "app.js", "'use strict'\n")
    write(project, "src/domains/my-requests/port.ts", "export interface Port {}\n")
    before = tree(project)

    static_data(project)
    static_data(project)

    assert tree(project) == before


@pytest.mark.parametrize("target", ["index.html", "folder", "link"])
def test_static_refuses_other_target(project: Path, target: str) -> None:
    write(project, "index.html", "<main></main>\n")
    if target == "folder":
        write(project, "data.js/own.txt", "mine\n")
    elif target == "link":
        (project / "data.js").symlink_to("index.html")
    name = target if target == "index.html" else "data.js"
    before = tree(project)

    result = prepare_static(project, name)

    assert result.returncode == 2, result.stdout + result.stderr
    assert result.stderr == f"prepare-model: {name}: the target must be a data.js file\n"
    assert tree(project) == before
    assert (project / "data.js").is_symlink() == (target == "link")
