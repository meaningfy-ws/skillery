"""The docs site: the strict build and the choice of `latest`."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.config_resolver import environment
from tools.docs_site import publish

ROOT = Path(__file__).resolve().parent.parent


needs_antora = pytest.mark.skipif(
    not (ROOT / "docs/node_modules/.bin/antora").exists(),
    reason="needs the docs toolchain (make install)",
)


def git(cwd, *args):
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@localhost",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=/dev/null",
            *args,
        ],
        cwd=cwd,
        check=True,
        capture_output=True,
    )


def small_site(root, link):
    """A committed repository with the real Makefile and playbook and two pages."""
    for name in (
        "Makefile",
        "docs/antora-playbook.local.yml",
        "docs/extensions",
        "docs/supplemental-ui",
    ):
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
@pytest.mark.parametrize(
    ("link", "passes"),
    [
        ("xref:other.adoc[]", True),
        ("xref:missing.adoc[]", False),
    ],
)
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


TEMPLATE_UI = ROOT / "skills/project-setup/assets/templates/docs/supplemental-ui"


def test_the_scaffolded_site_adds_to_the_main_stylesheet():
    """A supplemental css/site.css replaces the default UI's whole stylesheet (#961)."""
    assert [p.name for p in (TEMPLATE_UI / "css").iterdir()] == ["site-overrides.css"]
    assert "/css/site-overrides.css" in (TEMPLATE_UI / "partials/head-meta.hbs").read_text()


@needs_antora
def test_a_scaffolded_site_keeps_its_styling(tmp_path):
    subprocess.run(
        [
            "bash",
            str(ROOT / "skills/project-setup/scripts/scaffold.sh"),
            "-p",
            "demo",
            "-n",
            "Demo",
            "--target",
            str(tmp_path),
            "--skip-existing",
            "--no-lock",
        ],
        check=True,
        capture_output=True,
    )
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "scaffold")
    build = build_docs(tmp_path)
    assert build.returncode == 0, build.stdout + build.stderr
    site = tmp_path / "docs/build/site"
    assert ".nav-panel" in (site / "_/css/site.css").read_text()  # a rule of the default UI
    page = (
        site / "demo/index.html"
    ).read_text()  # versionless: no version, and no `~`, in an address
    assert page.index("/css/site.css") < page.index("/css/site-overrides.css")
    assert ".navbar" in (site / "_/css/site-overrides.css").read_text()


REPO_URL = "https://github.com/meaningfy-ws/skillery"


@needs_antora
@pytest.mark.parametrize(("docs_ref", "ref"), [("0ceb90db", "0ceb90db"), (None, "develop")])
def test_a_link_leaves_the_docs_folder(tmp_path, monkeypatch, docs_ref, ref):
    """A link to a repository file leads to it on GitHub at the built commit (DOCS_REF)."""
    monkeypatch.delenv("DOCS_REF", raising=False)
    if docs_ref:
        monkeypatch.setenv("DOCS_REF", docs_ref)
    links = [f"link:{REPO_URL}/{kind}/develop/skills/x[{kind}]" for kind in ("blob", "tree")]
    other = "link:https://github.com/other/repo/blob/develop/x[other]"
    small_site(tmp_path, "\n\n".join([*links, other]))
    build = build_docs(tmp_path)
    assert build.returncode == 0, build.stdout + build.stderr
    page = (tmp_path / ".gates/site/skillery/index.html").read_text()
    for kind in ("blob", "tree"):
        assert f'href="{REPO_URL}/{kind}/{ref}/skills/x"' in page
    assert 'href="https://github.com/other/repo/blob/develop/x"' in page


@pytest.mark.parametrize("name", ["antora-playbook.yml", "antora-playbook.local.yml"])
def test_every_playbook_pins_repository_links(name):
    assert "./extensions/repo-links.js" in (ROOT / "docs" / name).read_text()


@pytest.mark.parametrize(
    "name", ["Makefile", ".github/workflows/releases.yml", "tools/docs_site/publish.py"]
)
def test_no_docs_build_is_quietened(name):
    builds = [
        line.split("#")[0]
        for line in (ROOT / name).read_text().splitlines()
        if "antora" in line or "mkdocs build" in line or '"mike"' in line
    ]
    assert not [line for line in builds if "--quiet" in line or "--silent" in line or " -q" in line]


@pytest.mark.parametrize(
    ("version", "tags", "expected"),
    [
        ("5.0.0", [], True),
        ("5.0.0", ["v5.0.0", "v4.6.0"], True),
        ("5.10.0", ["v5.9.0", "v5.10.0"], True),
        ("4.6.0", ["v5.0.0", "v4.6.0"], False),
        ("5.0.0", ["v5.0.0", "nightly", "v6.0.0-rc1"], True),
    ],
)
def test_only_the_newest_release_takes_latest(version, tags, expected):
    assert publish.is_newest(version, tags) is expected


def write(root, files):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)


def commit(root, message):
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)


def show(root, spec):
    return subprocess.run(
        ["git", "show", spec], cwd=root, check=True, capture_output=True, text=True
    ).stdout


def object_id(root, spec):
    return subprocess.run(
        ["git", "rev-parse", spec], cwd=root, check=True, capture_output=True, text=True
    ).stdout.strip()


def publish_cli(cwd, *args):
    identity = {
        f"GIT_{who}_{what}": "t@localhost"
        for who in ("AUTHOR", "COMMITTER")
        for what in ("NAME", "EMAIL")
    }
    return subprocess.run(
        [sys.executable, str(ROOT / "tools/docs_site/publish.py"), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        env={**environment(), **identity},
    )


@pytest.fixture(name="published")
def published_fixture(tmp_path):
    """A repository whose `gh-pages` has spike 3's layout, with 5.1.0 as the only version."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "gh-pages")
    git(repo, "config", "core.hooksPath", "/dev/null")
    git(repo, "config", "commit.gpgsign", "false")
    entry = {"version": "5.1.0", "title": "5.1.0", "aliases": ["latest"]}
    write(
        repo,
        {
            ".nojekyll": "",
            "index.html": "to latest/",
            "versions.json": json.dumps([entry]),
            "5.1.0/index.html": "mkdocs",
            "latest/index.html": "mkdocs",
        },
    )
    commit(repo, "5.1.0")
    git(repo, "checkout", "-q", "-b", "main")
    git(repo, "tag", "v5.1.0")
    return repo


def deploy(repo, tmp_path, version, text):
    git(repo, "tag", "-f", f"v{version}")
    site = tmp_path / f"site-{version}-{text}"
    write(site, {"index.html": text, f"skillery/{text}.html": text})
    done = publish_cli(repo, "deploy", version, str(site))
    assert done.returncode == 0, done.stderr


def aliases(repo):
    return [(v["version"], v["aliases"]) for v in json.loads(show(repo, "gh-pages:versions.json"))]


def test_deploy_keeps_earlier_versions(published, tmp_path):
    before = {
        name: object_id(published, f"gh-pages:{name}")
        for name in ("5.1.0", "index.html", ".nojekyll")
    }
    deploy(published, tmp_path, "5.2.0", "antora")
    assert {name: object_id(published, f"gh-pages:{name}") for name in before} == before
    assert object_id(published, "gh-pages:latest") == object_id(published, "gh-pages:5.2.0")
    assert show(published, "gh-pages:latest/index.html") == "antora"
    assert aliases(published) == [("5.2.0", ["latest"]), ("5.1.0", [])]


def test_an_older_version_published_again_leaves_latest(published, tmp_path):
    deploy(published, tmp_path, "5.2.0", "old")
    deploy(published, tmp_path, "5.10.0", "newest")
    latest = object_id(published, "gh-pages:latest")
    deploy(published, tmp_path, "5.2.0", "again")
    assert object_id(published, "gh-pages:latest") == latest
    assert show(published, "gh-pages:5.2.0/index.html") == "again"
    assert "old.html" not in show(published, "gh-pages:5.2.0/skillery")
    assert aliases(published) == [("5.10.0", ["latest"]), ("5.2.0", []), ("5.1.0", [])]


def test_deploy_from_a_fresh_clone_pushes_gh_pages(published, tmp_path):
    """The release job has `origin/gh-pages` only, and archives the local branch afterwards."""
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--branch", "main", str(published), str(clone))
    git(clone, "config", "core.hooksPath", "/dev/null")
    git(clone, "config", "commit.gpgsign", "false")
    write(tmp_path / "site", {"index.html": "antora"})
    done = publish_cli(clone, "deploy", "5.1.0", str(tmp_path / "site"), "--push")
    assert done.returncode == 0, done.stderr
    assert show(published, "gh-pages:latest/index.html") == "antora"
    assert object_id(clone, "gh-pages") == object_id(published, "gh-pages")


def test_an_empty_build_is_not_published(published, tmp_path):
    (tmp_path / "site").mkdir()
    done = publish_cli(published, "deploy", "5.1.0", str(tmp_path / "site"))
    assert done.returncode == 1
    assert show(published, "gh-pages:5.1.0/index.html") == "mkdocs"


@pytest.mark.parametrize(
    ("files", "status"),
    [
        ({"docs/antora.yml": "name: skillery\n"}, 0),
        ({"mkdocs.yml": "site_name: skillery\n"}, 1),
    ],
)
def test_a_tag_without_antora_sources_is_refused(published, files, status):
    write(published, files)
    commit(published, "sources")
    git(published, "tag", "v5.2.0")
    done = publish_cli(published, "source-ref", "5.2.0")
    assert done.returncode == status, done.stderr
    assert done.stdout.strip() == ("v5.2.0" if status == 0 else "")


@pytest.mark.parametrize(
    ("subject", "expected"),
    [
        ("release: v5.0.0 (main 0ceb90db1234)", "0ceb90db1234"),
        ("chore: release 3.3.0", "v5.0.0"),
    ],
)
def test_docs_are_built_from_the_sources_of_the_release(subject, expected):
    assert publish.source_ref("v5.0.0", subject) == expected


@pytest.mark.parametrize("version", ["v5.0.0", "latest", "5.0", "5.0.0; rm -rf /"])
def test_a_version_is_three_numbers(version):
    with pytest.raises(ValueError):
        publish.is_newest(version, [])
