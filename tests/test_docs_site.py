"""The docs site: the strict build and the choice of `latest`."""

import shutil
import subprocess
from pathlib import Path

import pytest

from tools.docs_site import publish

ROOT = Path(__file__).resolve().parent.parent


needs_antora = pytest.mark.skipif(not (ROOT / "docs/node_modules/.bin/antora").exists(),
                                  reason="needs the docs toolchain (make install)")


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@localhost",
                    "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                   cwd=cwd, check=True, capture_output=True)


def small_site(root, link):
    """A committed repository with the real Makefile and playbook and two pages."""
    for name in ("Makefile", "docs/antora-playbook.local.yml", "docs/supplemental-ui"):
        source, target = ROOT / name, root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, target) if source.is_dir() else shutil.copy(source, target)
    files = {
        "docs/antora.yml": "name: skillery\nversion: ~\nnav:\n  - modules/ROOT/nav.adoc\n",
        "docs/modules/ROOT/nav.adoc": "* xref:index.adoc[]\n",
        "docs/modules/ROOT/pages/index.adoc": f"= Home\n\n{link}\n",
        "docs/modules/ROOT/pages/other.adoc": "= Other\n",
        "architecture/antora.yml": "name: skillery\nversion: ~\n",
        ".gitignore": ".gates/\nnode_modules\n",
    }
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "site")


def build_docs(root):
    (root / "docs/node_modules").symlink_to((ROOT / "docs/node_modules").resolve())
    return subprocess.run(["make", "build-docs"], cwd=root, capture_output=True, text=True)


@needs_antora
@pytest.mark.parametrize(("link", "passes"), [
    ("xref:other.adoc[]", True),
    ("xref:missing.adoc[]", False),
])
def test_make_build_docs_fails_on_a_broken_xref(tmp_path, link, passes):
    """The real target on a small site: a quiet flag once made strict pass everything."""
    small_site(tmp_path, link)
    build = build_docs(tmp_path)
    assert (build.returncode == 0) is passes, build.stdout + build.stderr


@needs_antora
def test_make_build_docs_builds_the_working_tree_of_a_linked_worktree(tmp_path):
    """Antora refuses a linked worktree; uncommitted and deleted files count as they are."""
    main, linked = tmp_path / "main", tmp_path / "linked"
    small_site(main, "xref:other.adoc[]")
    git(main, "worktree", "add", "-q", "--detach", str(linked))
    pages = linked / "docs/modules/ROOT/pages"
    (pages / "new.adoc").write_text("= New\n")
    (pages / "other.adoc").unlink()
    (pages / "index.adoc").write_text("= Home\n\nxref:new.adoc[]\n")
    build = build_docs(linked)
    assert build.returncode == 0, build.stdout + build.stderr
    assert (linked / ".gates/site/skillery/new.html").is_file()
    assert not (linked / ".gates/site/skillery/other.html").exists()


@pytest.mark.parametrize("name", ["Makefile", ".github/workflows/releases.yml",
                                  "tools/docs_site/publish.py"])
def test_no_docs_build_is_quietened(name):
    builds = [line.split("#")[0] for line in (ROOT / name).read_text().splitlines()
              if "antora" in line or "mkdocs build" in line or '"mike"' in line]
    assert not [line for line in builds if "--quiet" in line or "--silent" in line or " -q" in line]


@pytest.mark.parametrize(("version", "tags", "expected"), [
    ("5.0.0", [], True),
    ("5.0.0", ["v5.0.0", "v4.6.0"], True),
    ("5.10.0", ["v5.9.0", "v5.10.0"], True),
    ("4.6.0", ["v5.0.0", "v4.6.0"], False),
    ("5.0.0", ["v5.0.0", "nightly", "v6.0.0-rc1"], True),
])
def test_only_the_newest_release_takes_latest(version, tags, expected):
    assert publish.is_newest(version, tags) is expected


def test_mike_commands_for_the_newest_release():
    assert publish.mike_commands("5.0.0", newest=True, push=True) == [
        ["mike", "deploy", "--push", "--alias-type=copy", "--update-aliases", "5.0.0", "latest"],
        ["mike", "set-default", "--push", "latest"],
    ]


def test_mike_commands_for_an_older_release_leave_latest():
    assert publish.mike_commands("4.6.0", newest=False, push=False) == [
        ["mike", "deploy", "--alias-type=copy", "4.6.0"],
    ]


@pytest.mark.parametrize(("subject", "expected"), [
    ("release: v5.0.0 (main 0ceb90db1234)", "0ceb90db1234"),
    ("chore: release 3.3.0", "v5.0.0"),
])
def test_docs_are_built_from_the_sources_of_the_release(subject, expected):
    assert publish.source_ref("v5.0.0", subject) == expected


@pytest.mark.parametrize("version", ["v5.0.0", "latest", "5.0", "5.0.0; rm -rf /"])
def test_a_version_is_three_numbers(version):
    with pytest.raises(ValueError):
        publish.mike_commands(version, newest=True, push=False)
