"""Tests of the fit check template (source-changes task 3.1, D-6): a copy of the sample project as a
git repository with base develop, the script run as `python3 S [BASE [CHANGE]]`."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_fit.py"
FIXTURE = ROOT / "tests/fixtures/sample-project"
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]

ARCHITECTURE = "architecture/modules/architecture"
TABLES = f"{ARCHITECTURE}/examples"
ADR_PAGE = f"{ARCHITECTURE}/pages/decisions/adr-0001-record-architecture-decisions.adoc"
MODEL = "architecture/model"
ARCH = "needs an architecture shape"
MODELLING = "needs a modelling shape"


def git(cwd, *args):
    subprocess.run([*GIT, *args], cwd=cwd, check=True, capture_output=True)


def write(root: Path, name: str, text: str) -> None:
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def proposal(kind: str, appetite: str, declaration: str = "") -> str:
    changes = f"- {declaration}\n" if declaration else "- The order code caches its answers.\n"
    return f"## Appetite\n\n`{appetite}`: one stage.\n\n## Kind\n\n{kind}\n\n## What Changes\n\n{changes}"


def project(tmp_path: Path, change: str = "add-cache", text: str = "", branch: str = "") -> Path:
    root = tmp_path / "project"
    shutil.copytree(FIXTURE, root)
    git(root, "init", "-q", "-b", "develop")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    git(root, "checkout", "-q", "-b", branch or f"feature/{change}")
    write(root, f"openspec/changes/{change}/proposal.md", text or proposal("development", "SMALL"))
    return root


def edit(root: Path, name: str) -> None:
    path = root / name
    write(root, name, (path.read_text(encoding="utf-8") if path.is_file() else "") + "new line\n")


def run(root: Path, *args: str) -> tuple[int, list[str], str]:
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=root, capture_output=True, text=True, check=False
    )
    return done.returncode, done.stdout.splitlines(), done.stderr.strip()


# one row each of the spec outline "The fit of a change"; shape None: exit 0, nothing printed
FIT = {
    "table": ("add-cache", "development", "SMALL", f"{TABLES}/components.csv", "", ARCH),
    "model": ("add-cache", "development", "SMALL", f"{MODEL}/customer.yaml", "", MODELLING),
    "ride-along": (
        "add-cache",
        "development",
        "SMALL",
        f"{MODEL}/customer.yaml",
        "`customer.yaml`: ride-along, optional `nickname` slot",
        None,
    ),
    "ride-along-medium": (
        "add-cache",
        "development",
        "MEDIUM",
        f"{MODEL}/customer.yaml",
        "`customer.yaml`: ride-along, optional `nickname` slot",
        MODELLING,
    ),
    "not-a-ride-along": (
        "add-cache",
        "development",
        "SMALL",
        f"{MODEL}/customer.yaml",
        "`customer.yaml`: required slot, not a ride-along",
        MODELLING,
    ),
    "schema-ride-along": (
        "add-cache",
        "development",
        "SMALL",
        f"{MODEL}/schema.yaml",
        "`schema.yaml`: ride-along, optional `nickname` slot of `Customer`",
        None,
    ),
    "element-named-first": (
        "add-cache",
        "development",
        "SMALL",
        f"{MODEL}/schema.yaml",
        "`customer` schema: optional `nickname` slot, ride-along",
        MODELLING,
    ),
    "generated": (
        "add-cache",
        "development",
        "SMALL",
        f"{MODEL}/generated/neo4j/constraints.cypher",
        "",
        None,
    ),
    "readers": (
        "add-cache",
        "development",
        "SMALL",
        "architecture/readers.txt",
        "`architecture/readers.txt`: ride-along",
        None,
    ),
    "table-ride-along": (
        "add-cache",
        "development",
        "SMALL",
        f"{TABLES}/components.csv",
        f"`{TABLES}/components.csv`: ride-along",
        ARCH,
    ),
    "risks": ("add-cache", "development", "SMALL", f"{TABLES}/risks.csv", "", ARCH),
    "new-table": ("add-cache", "development", "SMALL", f"{TABLES}/nodes.csv", "", ARCH),
    "use-case": (
        "add-cache",
        "development",
        "SMALL",
        "architecture/use-cases/order/spec.md",
        "",
        None,
    ),
    "use-case-table": ("add-cache", "development", "SMALL", f"{TABLES}/use-cases.csv", "", None),
    "adr-page": ("add-cache", "development", "SMALL", ADR_PAGE, f"`{ADR_PAGE}`: ride-along", ARCH),
    "general-kind": ("shape-api", "general", "SMALL", f"{TABLES}/components.csv", "", None),
}


@pytest.mark.parametrize(
    "change,kind,appetite,file,declaration,shape", FIT.values(), ids=FIT.keys()
)
def test_fit_of_a_change(tmp_path, change, kind, appetite, file, declaration, shape):
    root = project(tmp_path, change, proposal(kind, appetite, declaration))
    edit(root, file)
    line = f"{file}: {shape}: {change} is a development change"
    assert run(root) == ((1, [line], "") if shape else (0, [], ""))


def test_fit_reads_committed_and_deleted_files_in_path_order(tmp_path):
    root = project(tmp_path)
    (root / TABLES / "risks.csv").unlink()
    edit(root, f"{MODEL}/customer.yaml")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "change")
    code, out, _ = run(root)
    assert code == 1
    assert [line.split(":")[0] for line in out] == [f"{MODEL}/customer.yaml", f"{TABLES}/risks.csv"]


def test_fit_finds_the_change(tmp_path):
    root = project(tmp_path, branch="feature/add-cache-t2-1")
    edit(root, f"{TABLES}/components.csv")
    assert run(root)[0] == 1
    # CHANGE wins over the branch
    write(root, "openspec/changes/shape-api/proposal.md", proposal("general", "SMALL"))
    assert run(root, "develop", "shape-api") == (0, [], "")
    git(root, "checkout", "-q", "-b", "main")
    assert run(root) == (0, [], "")
    assert run(root, "develop", "add-cache")[0] == 1
    # an archived change is done
    (root / "openspec/changes/archive").mkdir()
    (root / "openspec/changes/add-cache").rename(
        root / "openspec/changes/archive/2026-12-22-add-cache"
    )
    assert run(root, "develop", "add-cache") == (0, [], "")


def test_fit_reads_the_head_branch_of_a_detached_checkout(tmp_path, monkeypatch):
    """A pull request checkout in CI has no current branch; the runner names it in GITHUB_HEAD_REF."""
    root = project(tmp_path)
    edit(root, f"{TABLES}/components.csv")
    git(root, "checkout", "-q", "--detach")
    monkeypatch.delenv("GITHUB_HEAD_REF", raising=False)
    assert run(root) == (0, [], "")
    monkeypatch.setenv("GITHUB_HEAD_REF", "feature/add-cache")
    assert run(root)[0] == 1


@pytest.mark.parametrize(
    "text",
    [
        "## Appetite\n\nSMALL\n",
        proposal("developmnt", "SMALL"),
        proposal("<!-- development -->", "SMALL"),
    ],
    ids=["no-kind", "misspelt", "only-a-comment"],
)
def test_fit_errors(tmp_path, text):
    root = project(tmp_path, text=text)
    assert run(root) == (2, [], "check-fit: add-cache: no known kind in proposal.md")


def test_fit_errors_on_an_unknown_base(tmp_path):
    code, out, err = run(project(tmp_path), "nosuchbase")
    assert (code, out) == (2, [])
    assert err.startswith("check-fit: cannot read: ")
    assert "nosuchbase" in err


@pytest.mark.parametrize("base", ["--independent", "--octopus"])
def test_fit_refuses_a_base_that_is_an_option(tmp_path, base):
    code, out, err = run(project(tmp_path), base)
    assert (code, out) == (2, [])
    assert err == f"check-fit: cannot read: the base {base} is an option, not a branch or commit"


def test_fit_errors_outside_a_git_repository(tmp_path):
    code, out, err = run(tmp_path)
    assert (code, out) == (2, [])
    assert err.startswith("check-fit: cannot read: ")


def test_fit_reads_a_kind_after_a_two_line_comment(tmp_path):
    root = project(
        tmp_path,
        text=proposal(
            "<!-- One kind, as\nthe first word -->\n**Development**, code only.", "SMALL"
        ),
    )
    edit(root, f"{TABLES}/components.csv")
    assert run(root)[0] == 1
