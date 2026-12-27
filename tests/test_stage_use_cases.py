"""The copy step that turns the use case files into Antora pages (generated-views D-6, D-7)."""

from __future__ import annotations

import csv
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.config_resolver import environment

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "skills/project-setup/assets/templates"
SCRIPT = TPL / "docs/stage_use_cases.py"

HEADER = (
    "id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation,file,refines"
)
TABLE = "architecture/modules/architecture/examples/use-cases.csv"
NAV = "modules/architecture/nav-use-cases.adoc"
PAGES = "modules/architecture/pages/use-cases"


def row(id_: str, status: str, file: str) -> str:
    return f"{id_},Title,{status},,,,,,{file},"


def spec(folder: str) -> str:
    return f"architecture/use-cases/{folder}/spec.md"


def seed(
    repo: Path,
    rows: list[str] | None,
    folders: tuple[str, ...] = (),
    *,
    encoding: str = "utf-8",
    header: str = HEADER,
) -> None:
    """A repository root with its use case table (none when `rows` is None) and use case files."""
    table = repo / TABLE
    table.parent.mkdir(parents=True, exist_ok=True)
    table.unlink(missing_ok=True)
    if rows is not None:
        table.write_bytes("".join(f"{line}\n" for line in [header, *rows]).encode(encoding))
    for folder in folders:
        path = repo / spec(folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"# UC-W1 {folder}\n\n## Purpose\nOne line of {folder}.\n".encode())


def run(repo: Path, out: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(repo / TABLE), str(repo), str(out)],
        capture_output=True,
        text=True,
        check=False,
    )


def pages(out: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in (out / PAGES).glob("*")}


def test_pages_and_navigation(tmp_path):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(
        repo,
        [
            row("UC-W2", "present", spec("ship-order")),
            row("UC-W1", "present", spec("place-order")),
            row("UC-B1.1", "present", spec("place-order")),
        ],
        ("place-order", "ship-order"),
    )

    done = run(repo, out)

    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert pages(out) == {
        f"{name}.adoc": (repo / spec(name)).read_bytes() for name in ("place-order", "ship-order")
    }
    assert (out / NAV).read_bytes() == (
        b"* Use cases\n** xref:use-cases/place-order.adoc[]\n** xref:use-cases/ship-order.adoc[]\n"
    )
    assert not list(out.rglob("antora.yml"))


@pytest.mark.parametrize("rows", [None, []], ids=["table-absent", "header-only"])
def test_no_rows(tmp_path, rows):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(repo, rows)

    done = run(repo, out)

    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert (out / NAV).read_bytes() == b""
    assert pages(out) == {}


@pytest.mark.parametrize(
    ("rows", "header", "line"),
    [
        (
            [row("UC-W1", "present", "openspec/specs/a/spec.md")],
            HEADER,
            "use-cases.csv: UC-W1: file: ",
        ),
        (
            [row("UC-W1", "draft", "architecture/use-cases/../spec.md")],
            HEADER,
            "use-cases.csv: UC-W1: file: ",
        ),
        (
            [row("UC-W1", "present", "architecture/use-cases/a/../../x/spec.md")],
            HEADER,
            "use-cases.csv: UC-W1: file: ",
        ),
        ([row("UC-W1", "present", spec("gone"))], HEADER, "use-cases.csv: UC-W1: file: "),
        (
            [row("UC-W1", "present", spec("a")).replace(",", ";")],
            HEADER.replace(",", ";"),
            "use-cases.csv: header: id: ",
        ),
    ],
    ids=["other-form", "parent-folder", "nested-parent", "missing-present", "semicolons"],
)
def test_refusals(tmp_path, rows, header, line):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(repo, rows, header=header)

    done = run(repo, out)

    assert done.returncode == 1, done.stderr
    assert done.stderr.startswith(line), done.stderr
    assert len(done.stderr.splitlines()) == 1
    assert not out.exists()


def test_refusals_not_utf8(tmp_path):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(repo, ["UC-W1,café,present,,,,,,,"], encoding="latin-1")

    done = run(repo, out)

    assert done.returncode == 2
    assert done.stderr == f"stage-use-cases: cannot read {repo / TABLE}\n"
    assert not out.exists()


def test_byte_order_mark_is_read(tmp_path):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(repo, [row("UC-W1", "present", spec("a"))], ("a",), encoding="utf-8-sig")

    done = run(repo, out)

    assert done.returncode == 0, done.stderr
    assert set(pages(out)) == {"a.adoc"}


@pytest.mark.parametrize("status", ["planned", "draft"])
def test_planned_file_missing_is_skipped(tmp_path, status):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(repo, [row("UC-W1", "present", spec("a")), row("UC-W2", status, spec("later"))], ("a",))

    done = run(repo, out)

    assert (done.returncode, done.stderr) == (0, "")
    assert set(pages(out)) == {"a.adoc"}
    assert b"later" not in (out / NAV).read_bytes()


FOLDERS = ("a", "b-2", "c")
STATE = st.tuples(
    st.lists(
        st.tuples(st.sampled_from(FOLDERS), st.sampled_from(["present", "planned"])), max_size=5
    ),
    st.sets(st.sampled_from(FOLDERS)),
)


@settings(max_examples=25, deadline=None)
@given(first=STATE, second=STATE)
def test_pages_match_the_table(first, second):
    """INV-3: whatever the last build left, `<out>` holds one page per distinct existing file."""
    with tempfile.TemporaryDirectory() as folder:
        repo = Path(folder).resolve() / "repo"  # the script refuses an `out` reached by a link
        out = repo / "build/use-cases"
        for rows, present_files in (first, second):
            shutil.rmtree(repo / "architecture", ignore_errors=True)  # `out` keeps the last state
            # a present row always has its file: a missing one is a refusal, tested above
            files = present_files | {name for name, status in rows if status == "present"}
            seed(
                repo,
                [row(f"UC-W{i}", status, spec(name)) for i, (name, status) in enumerate(rows)],
                tuple(files),
            )

            done = run(repo, out)

            assert done.returncode == 0, done.stderr
            expected = sorted({name for name, _ in rows if name in files})
            assert sorted(pages(out)) == [f"{name}.adoc" for name in expected]


# ---- nothing outside the use case folder is published or written -----------------

SECRET = b"TOKEN=not-for-the-site\n"


@pytest.mark.parametrize(
    ("link", "target"),
    [
        ("architecture/use-cases/a/spec.md", "../outside/spec.md"),
        ("architecture/use-cases/a", "../outside"),
        ("architecture/use-cases", "../outside-tree"),
        ("architecture/use-cases/a/spec.md", ".env"),
    ],
    ids=["file-out-of-repo", "folder-out-of-repo", "use-cases-out-of-repo", "secret-in-repo"],
)
def test_symlink_is_not_published(tmp_path, link, target):
    repo, out = tmp_path / "repo", tmp_path / "repo/build/use-cases"
    seed(repo, [row("UC-W1", "present", spec("a"))])
    for secret in (
        tmp_path / "outside/spec.md",
        tmp_path / "outside-tree/a/spec.md",
        repo / ".env",
    ):
        secret.parent.mkdir(parents=True, exist_ok=True)
        secret.write_bytes(SECRET)
    source = tmp_path / target[3:] if target.startswith("../") else repo / target
    (repo / link).parent.mkdir(parents=True, exist_ok=True)
    (repo / link).symlink_to(source)

    done = run(repo, out)

    assert SECRET not in pages(out).values()
    assert done.returncode == 1, done.stderr
    assert spec("a") in done.stderr


def test_symlinked_build_folder_is_left_alone(tmp_path):
    """The collector writes to build/use-cases: a `build` link must not move that out of the repo."""
    repo, outside = tmp_path / "repo", tmp_path / "outside"
    seed(repo, [row("UC-W1", "present", spec("a"))], ("a",))
    (outside / "use-cases").mkdir(parents=True)
    (outside / "use-cases/keep.txt").write_text("keep", encoding="utf-8")
    (repo / "build").symlink_to(outside)

    done = run(repo, repo / "build/use-cases")

    assert (outside / "use-cases/keep.txt").exists()
    assert sorted(path.name for path in (outside / "use-cases").iterdir()) == ["keep.txt"]
    assert done.returncode == 1, done.stderr


def test_build_linked_inside_the_repository_is_left_alone(tmp_path):
    """`build -> architecture` stays in the repository, and would replace the use cases themselves."""
    repo = tmp_path / "repo"
    seed(repo, [row("UC-W1", "present", spec("a"))], ("a",))
    (repo / "build").symlink_to(repo / "architecture")

    done = run(repo, repo / "build/use-cases")

    assert (repo / spec("a")).is_file()
    assert done.returncode == 1, done.stderr


@pytest.mark.parametrize("out", ["repo", "outside"], ids=["the-repo-itself", "beside-the-repo"])
def test_out_is_a_folder_inside_the_repository(tmp_path, out):
    repo = tmp_path / "repo"
    seed(repo, [row("UC-W1", "present", spec("a"))], ("a",))
    (tmp_path / "outside").mkdir()

    done = run(repo, tmp_path / out)

    assert done.returncode == 1, done.stderr
    assert (repo / spec("a")).is_file()
    assert not list((tmp_path / "outside").iterdir())


# ---- the templates state what the site cannot render (D-9) ---------------------

RULE = "no Markdown links, tables or HTML comments; cite identifiers"


@pytest.mark.parametrize(
    ("name", "place", "before"),
    [
        ("use-case-template-white.md", r"## Purpose\n(<[^>]*>)", ""),
        ("use-case-template-blue.md", r"\A(<!--.*?-->)", "leave this comment out"),
    ],
    ids=["white", "blue"],
)
def test_templates_state_the_rule(name, place, before):
    text = (ROOT / "skills/architecture/assets" / name).read_text(encoding="utf-8")
    words = " ".join(re.search(place, text, re.S).group(1).split()).lower()
    assert RULE.lower() in words
    assert before in words.split(RULE.lower())[0]


# ---- the built site (D-7, D-8): downloads packages, so only with RUN_ANTORA=1 ---

FIXTURE = ROOT / "tests/fixtures/sample-project"
SCAFFOLD = ROOT / "skills/project-setup/scripts/scaffold.sh"
EXAMPLES = Path("architecture/modules/architecture/examples")

needs_antora = pytest.mark.skipif(
    environment().get("RUN_ANTORA") != "1", reason="set RUN_ANTORA=1 to build the site"
)


def make(repo: Path, target: str) -> subprocess.CompletedProcess:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"MAKEFLAGS", "MAKEFILES", "MFLAGS", "MAKELEVEL"}
    }
    return subprocess.run(
        ["make", target], cwd=repo, env=env, capture_output=True, text=True, check=False
    )


def build_docs(repo: Path) -> subprocess.CompletedProcess:
    shutil.rmtree(
        repo / "docs/build", ignore_errors=True
    )  # Antora keeps the pages of the last build
    return make(repo, "build-docs")


@pytest.fixture(scope="module")
def site(tmp_path_factory) -> Path:
    """A scaffolded product in a git repository, with the fixture's use cases and the toolchain."""
    repo = tmp_path_factory.mktemp("site") / "repo"
    subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            "product",
            "--no-lock",
            "--no-infra",
            "--target",
            str(repo),
            "--skip-existing",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    shutil.copy(FIXTURE / EXAMPLES / "use-cases.csv", repo / EXAMPLES)
    shutil.copytree(
        FIXTURE / "architecture/use-cases", repo / "architecture/use-cases", dirs_exist_ok=True
    )
    for command in (
        ["init", "-q", "-b", "develop"],
        ["add", "-A"],
        [
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.org",
            "commit",
            "-qm",
            "init",
            "--no-verify",
        ],
    ):
        subprocess.run(["git", *command], cwd=repo, check=True, capture_output=True)
    done = make(repo, "install-antora")
    assert done.returncode == 0, done.stdout + done.stderr
    return repo


@pytest.fixture
def project(site, tmp_path) -> Path:
    repo = tmp_path / "repo"
    shutil.copytree(site, repo, symlinks=True)
    return repo


def use_case_pages(repo: Path) -> dict[str, str]:
    return {
        path.stem: path.read_text(encoding="utf-8")
        for path in (repo / "docs/build/site").glob("**/use-cases/*.html")
    }


def texts(page: str, pattern: str) -> list[str]:
    return [
        html.unescape(re.sub(r"<[^>]+>", "", found)).strip()
        for found in re.findall(pattern, page, re.S)
    ]


@needs_antora
def test_site_shows_each_use_case(project):
    with (project / EXAMPLES / "use-cases.csv").open(encoding="utf-8", newline="") as handle:
        files = {
            row["file"]
            for row in csv.DictReader(handle)
            if row["file"] and (project / row["file"]).is_file()
        }
    titles = {
        Path(file).parent.name: (project / file)
        .read_text(encoding="utf-8")
        .splitlines()[0]
        .removeprefix("# ")
        for file in files
    }

    done = build_docs(project)

    assert done.returncode == 0, done.stdout + done.stderr
    built = use_case_pages(project)
    assert built and set(built) == set(titles)
    for name, page in built.items():
        assert texts(page, r"<h1[^>]*>(.*?)</h1>") == [titles[name]]
        links = texts(page, r'<a class="nav-link"[^>]*>(.*?)</a>')
        assert set(titles.values()) <= set(links) and "Getting Started" in links

    table = project / EXAMPLES / "use-cases.csv"
    table.write_text(table.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    done = build_docs(project)

    assert done.returncode == 0, done.stdout + done.stderr
    assert use_case_pages(project) == {}
    assert list((project / "docs/build/site").glob("**/*.html"))


@needs_antora
def test_link_to_a_removed_use_case_fails(project):
    page = project / "docs/modules/ROOT/pages/index.adoc"
    with page.open("a", encoding="utf-8") as handle:
        handle.write("\nxref:architecture:use-cases/process-request.adoc[The request]\n")
    done = build_docs(project)
    assert done.returncode == 0, done.stdout + done.stderr

    table = project / EXAMPLES / "use-cases.csv"
    table.write_text(table.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    shutil.rmtree(project / "architecture/use-cases/process-request")
    done = build_docs(project)

    assert done.returncode != 0
    assert "use-cases/process-request.adoc" in done.stdout + done.stderr


@needs_antora
def test_missing_included_table_fails(project):
    table = project / EXAMPLES / "drivers.csv"
    table.write_text(table.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    done = build_docs(project)
    assert done.returncode == 0, done.stdout + done.stderr

    table.unlink()
    done = build_docs(project)

    assert done.returncode != 0
    assert "example$drivers.csv" in done.stdout + done.stderr
